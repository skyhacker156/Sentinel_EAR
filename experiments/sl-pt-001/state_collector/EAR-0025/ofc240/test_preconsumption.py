"""OFC-240 author tests (NOT independent verification): FD-SESSION-2 pre-consumption readiness in the ACTUAL CLI path
(p21_paper.main). Early refusal must leave the release unconsumed, the private home and journal folders byte-identical,
and must not read credentials, construct a broker or market, or call execute. Counter equivalence with the engine's
own restore; runtime revalidation retained. Real-shape RT04 history from ofc237.
Run from harness/ with PYTHONPATH=.:tests_i:<EAR-0025>/ofc164:<EAR-0025>/ofc199:<EAR-0025>/ofc218:<EAR-0025>/ofc237
"""
import hashlib
import hmac
import json
import os
import shutil
import unittest
from pathlib import Path
from unittest import mock

import test_session_rt04 as X
import test_single_start as SS
from sl_pt_001i import p21_paper as PP
from sl_pt_001i import binding as BD
from sl_pt_001i import lifecycle as LC
from sl_pt_001i.journal import Journal

NS, COMMIT = X.NS, X.COMMIT
setUpModule, tearDownModule = X.setUpModule, X.tearDownModule


def snapshot(*dirs):
    out = {}
    for d in dirs:
        for p in sorted(Path(d).rglob("*")):
            out[str(p)] = p.read_bytes() if p.is_file() else None
    return out


class Spy(dict):
    """os.environ stand-in that records any credential read."""
    reads = None

    def get(self, k, default=None):
        if k.startswith("APCA"):
            Spy.reads.append(k)
        return super().get(k, default)


class PreConsumption(unittest.TestCase):
    setUp = X.RT04.setUp

    def prepare(self, **hist):
        self.history(**hist)
        self.release_over = {"experiment_id": "SLPT001-P21-RT04"}
        self.renewal = self.stepf()
        self.release_over = {}
        rep = {"verdict": "PREFLIGHT_PASS", "proposed_policy": {"kind": "P21_ENVELOPE_POLICY",
                                                                 "digest": self.policy.digest(), "fields": self.policy.fields()}}
        self.report = self.tmp / "preflight_report.json"
        self.report.write_bytes(json.dumps(rep).encode())

    def release(self, **over):
        rec = SS.with_session(self, dict(self.rec("start"), **dict(
            {"experiment_id": "SLPT001-P21-RT04", "policy_digest": self.policy.digest(),
             "d11r_report_sha256": hashlib.sha256(self.report.read_bytes()).hexdigest()}, **over)))
        self.n += 1
        path = self.tmp / f"FD-D13S_{self.n}.json"
        path.write_bytes(json.dumps(rec).encode())
        return path, hashlib.sha256(path.read_bytes()).hexdigest()

    def cli(self, path, sha, journal_dir=None, pred=None):
        """Run the real main() for start; record every call past the pre-check."""
        calls = {"consume": [], "execute": [], "broker": [], "market": []}
        Spy.reads = []
        env = Spy({k: v for k, v in os.environ.items() if not k.startswith("APCA")})
        env.update({"APCA_API_KEY_ID": "k", "APCA_API_SECRET_KEY": "s"})
        real_consume = PP.consume_release
        argv = ["start", "--release-record", str(path), "--release-sha256", sha, "--adopt-policy-digest",
                self.policy.digest(), "--d11r-report", str(self.report), "--journal-dir", str(journal_dir or self.root),
                "--out", str(self.tmp / f"cli{self.n}"), "--renewal", str(self.renewal),
                "--predecessor-closure", str(pred or self.pred)]
        with mock.patch.object(PP, "code_identity", lambda h: (COMMIT, "t" * 40)), \
                mock.patch.object(BD, "default_home", lambda: str(self.home)), \
                mock.patch.object(PP, "_now", self.clock), \
                mock.patch.object(PP.os, "environ", env), \
                mock.patch.object(PP, "consume_release", lambda h, s: (calls["consume"].append(s), real_consume(h, s))), \
                mock.patch.object(PP, "execute", lambda *a, **k: calls["execute"].append(a) or 0), \
                mock.patch("sl_pt_001i.order_transport.paper_broker", lambda *a: calls["broker"].append(a) or (None, None)), \
                mock.patch("sl_pt_001i.live_market.LiveMarket", lambda *a: calls["market"].append(a)):
            try:
                rc, msg = PP.main(argv), ""
            except SystemExit as e:
                rc, msg = "refused", str(e)
        return rc, msg, calls

    def state_dir(self):
        return Path(os.path.realpath(self.root)) / "sl_pt_001i_state_paper"

    def assert_early_refusal(self, path, sha, why, **kw):
        before = snapshot(self.home, self.state_dir())
        jbytes = (self.state_dir() / "journal.jsonl").read_bytes()
        rc, msg, calls = self.cli(path, sha, **kw)
        self.assertEqual(rc, "refused")
        self.assertIn("pre-consumption readiness", msg)
        self.assertIn(why, msg)
        self.assertIn("release NOT consumed", msg)
        self.assertFalse((Path(self.home) / "releases" / f"{sha}.consumed").exists())        # release unused
        self.assertEqual(calls, {"consume": [], "execute": [], "broker": [], "market": []})   # no I/O path reached
        self.assertEqual(Spy.reads, [])                                                       # no credential read
        self.assertEqual((self.state_dir() / "journal.jsonl").read_bytes(), jbytes)           # journal byte-identical
        self.assertEqual(snapshot(self.home, self.state_dir()), before)                        # nothing created/changed
        return msg

    # ------------------------------------------------------------ early refusals through main()
    def test_C1_daily_cap(self):
        self.prepare(recent_intents=4)
        self.assert_early_refusal(*self.release(), "prospective daily entry capacity exhausted (R19 6/6")

    def test_C2_loss_stop(self):
        self.prepare()
        Journal(self.journal().path).append("ROUND_CLOSED", {"t_ns": str(self.clock() - 3600 * NS), "pnl": "-15.00"})
        self.assert_early_refusal(*self.release(), "daily loss stop (R20)")

    def test_C3_transition_already_used(self):
        self.prepare()
        Journal(self.journal().path).append("SESSION_OPEN", {"end_ns": "1", "transition": "FD-SESSION-1",
                                                             "release_sha256": "f" * 64})
        self.assert_early_refusal(*self.release(), "transition already used")

    def test_C4_journal_lock_held(self):
        self.prepare()
        (self.state_dir() / "state.lock").write_text("held")
        self.assert_early_refusal(*self.release(), "state.lock")

    def test_C5_not_registered_root(self):
        self.prepare()
        other = self.tmp / "other_root"
        shutil.copytree(self.state_dir(), other / "sl_pt_001i_state_paper")
        self.assert_early_refusal(*self.release(), "not the registered paper state root", journal_dir=other)

    def test_C6_journal_integrity(self):
        self.prepare()
        jp = self.state_dir() / "journal.jsonl"
        lines = jp.read_text().splitlines()
        lines[1] = lines[1].replace('"43715.16"', '"43715.17"')
        jp.write_text("\n".join(lines) + "\n")
        self.assert_early_refusal(*self.release(), "journal integrity")

    def test_C7_predecessor_continuity(self):
        self.prepare()
        bad = self.tmp / "badpred"
        shutil.copytree(self.pred, bad)
        X.T.Corrections.remanifest(self, bad, PP.CLOSURE_FILE, lambda d: d["outcome"].update(classification="RESIDUAL"))
        self.assert_early_refusal(*self.release(), "predecessor continuity", pred=bad)

    def test_C8_r17_cutoff(self):
        """Admission passes (FD-C-4 deadlines relative to issued), but the pre-check clock is past the entry deadline."""
        self.prepare()
        path, sha = self.release()
        rec = json.loads(path.read_bytes())
        late = PP._utc_ns(rec["entry_deadline_utc"]) + NS
        with mock.patch.object(PP, "check_release", lambda *a: (rec, sha)):
            self.clock.t = late
            self.assert_early_refusal(path, sha, "entry cutoff before session end (R17)")

    def test_C9_unused_release_can_be_presented_again_but_is_rechecked(self):
        """Refusal leaves the release unused until its own expiry; presenting it again re-runs every check (no
        automatic retry exists; any re-presentation is a separate founder act)."""
        self.prepare(recent_intents=4)
        path, sha = self.release()
        self.assert_early_refusal(path, sha, "R19 6/6")
        self.assert_early_refusal(path, sha, "R19 6/6")

    # ------------------------------------------------------------ OFC-242: receipt VALUE bound to the paper commitment
    def set_receipt(self, value):
        rp = Path(self.home) / "registry" / "registry.json"
        reg = json.loads(rp.read_bytes())
        key = BD.file_sha256(str(Path(self.renewal) / PP.RENEWAL_FILE))
        self.assertIn(key, reg["d11_receipts"])
        self.assertTrue(hmac.compare_digest(reg["d11_receipts"][key], reg["paper"]["commitment"]))   # starts matching
        if value is None:
            reg["d11_receipts"].pop(key)
        else:
            reg["d11_receipts"][key] = value
        rp.write_bytes(json.dumps(reg).encode())

    def test_C10_receipt_value_mismatch(self):
        """Codex OFC-241: the renewal digest is registered but its receipt value contradicts the paper commitment."""
        self.prepare()
        self.set_receipt("0" * 64)
        self.assert_early_refusal(*self.release(), "binding receipt does not equal the registered paper commitment")

    def test_C11_receipt_value_empty(self):
        self.prepare()
        self.set_receipt("")
        self.assert_early_refusal(*self.release(), "binding receipt does not equal the registered paper commitment")
        rp = Path(self.home) / "registry" / "registry.json"                  # both empty: still refused (checker
        reg = json.loads(rp.read_bytes()); reg["paper"]["commitment"] = ""    # requires a non-empty value)
        rp.write_bytes(json.dumps(reg).encode())
        self.assert_early_refusal(*self.release(), "binding receipt does not equal the registered paper commitment")

    def test_C12_receipt_absent_still_refused(self):
        self.prepare()
        self.set_receipt(None)
        self.assert_early_refusal(*self.release(), "renewal has no registered binding receipt")

    # ------------------------------------------------------------ positive: pre-check passes, then consume
    def test_P1_pass_then_consume_then_credentials(self):
        self.prepare()
        path, sha = self.release()
        jbytes = (self.state_dir() / "journal.jsonl").read_bytes()
        rc, msg, calls = self.cli(path, sha)
        self.assertEqual((rc, msg), (0, ""))
        self.assertEqual(calls["consume"], [sha])
        self.assertTrue((Path(self.home) / "releases" / f"{sha}.consumed").exists())
        self.assertEqual(len(calls["broker"]), 1)
        self.assertEqual(len(calls["execute"]), 1)
        self.assertEqual(Spy.reads, ["APCA_API_KEY_ID", "APCA_API_SECRET_KEY"])               # only after the check
        self.assertEqual((self.state_dir() / "journal.jsonl").read_bytes(), jbytes)           # pre-check wrote nothing

    # ------------------------------------------------------------ counter equivalence with the engine's restore
    def restored(self, records):
        e = LC.Engine.__new__(LC.Engine)
        e.journal = type("J", (), {"records": records})()
        e.auths, e.auth_state, e.orders, e.ambiguous = {}, {}, {}, {}
        e.entries, e.session_entries, e.realized, e.session_end_ns = [], 0, [], None
        e._round_open_cash, e._pending_dust_ack = None, None
        e.ledger = type("L", (), {"halted": None})()
        LC.Engine._restore(e)
        return {"entries": e.entries, "session_entries": e.session_entries, "realized": e.realized,
                "session_end_ns": e.session_end_ns}

    def test_E1_counter_equivalence(self):
        cases = []
        self.prepare(recent_intents=2)
        cases.append(list(self.journal().records))                                              # pre-RT04 shape
        Journal(self.journal().path).append("ROUND_CLOSED", {"t_ns": str(self.clock()), "pnl": "-1.25"})
        cases.append(list(self.journal().records))
        code, out, _ = self.rt04()                                                              # RT04 transition + fill
        cases.append(list(self.journal().records))
        for J in cases:
            st = PP.journal_capacity(J)
            self.assertEqual({k: st[k] for k in ("entries", "session_entries", "realized", "session_end_ns")},
                             self.restored(J))
        self.assertEqual(PP.journal_capacity(cases[0])["session_entries"], 3)                   # exhausted pre-RT04
        self.assertEqual(PP.journal_capacity(cases[2])["session_entries"], 1)                   # RT04 session
        self.assertEqual(len(PP.journal_capacity(cases[2])["transitions"]), 1)

    # ------------------------------------------------------------ runtime revalidation retained
    def test_R1_runtime_revalidation_after_intercheck_change(self):
        """Inter-check race limit: the journal changes after the pre-check (simulated second writer); the runtime
        revalidation under the locks still refuses before any session/START/intent/POST."""
        self.prepare()
        n0, p0 = len(self.journal().records), len(self.posts())
        real = PP.start_readiness_failures

        def late_writer(eng, rec, now):
            eng.journal.append("SESSION_OPEN", {"end_ns": "1", "transition": "FD-SESSION-1", "release_sha256": "e" * 64})
            st = real(eng, rec, now)
            return st
        with mock.patch.object(PP, "start_readiness_failures", late_writer):
            with self.assertRaisesRegex(SystemExit, "transition already used"):
                self.rt04()
        R = self.journal().records[n0:]
        self.assertEqual(len(self.posts()), p0)
        self.assertFalse([r for r in R if r["type"] in ("P21_START_AUTHORITY", "SEND_INTENT")])
        self.assertEqual([r["body"].get("release_sha256") for r in R if r["type"] == "SESSION_OPEN"], ["e" * 64])


for _n in ("utc", "broker", "execute", "posts", "registry", "stepf", "journal", "answer"):
    setattr(PreConsumption, _n, X.T.Paper.__dict__[_n])
for _n in ("rec", "write", "history", "legacy_prefix", "rt04", "advance_at_auto", "venue_quote"):
    setattr(PreConsumption, _n, X.RT04.__dict__[_n])
PreConsumption.start = SS.SingleStart.start


if __name__ == "__main__":
    unittest.main(verbosity=1)
