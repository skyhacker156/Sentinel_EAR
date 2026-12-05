"""Claude OFC-105 adversarial cases for Codex P2.1 C8 (persisted Stage D export and closure bundle).
Offline, synthetic StubBroker only. Run from the candidate harness:
    ORACLE_DIR=<EAR-0025> PYTHONPATH=.:tests_i python -B <EAR-0025>/ofc105_claude_c8_adversarial_test.py
"""
from fractions import Fraction as F
from pathlib import Path
import json, os, shutil, sys, tempfile, unittest

sys.path.insert(0, os.environ["ORACLE_DIR"])
from ofc103_claude_adversarial_test import Base, raw
from sl_pt_001.evidence import jcs_bytes, sha256_hex
from sl_pt_001i.journal import Journal
from sl_pt_001i.p21_closure import verify_fixture_bundle, write_fixture_bundle
from sl_pt_001i.p21_stage_d import FILENAME, MANIFEST, export_stage_d, verify_stage_d


def rechain(folder, edit, result_edit=None):
    """Rewrite journal.jsonl through edit(type, body)->body|None (None drops the row), re-chain, re-manifest.
    Models a forger with full write access to the private bundle (no external anchor)."""
    src = Journal(str(folder / "journal.jsonl"))
    rows = [(r["type"], dict(r["body"])) for r in src.records]
    os.remove(folder / "journal.jsonl")
    out = Journal(str(folder / "journal.jsonl"))
    for t, b in rows:
        nb = edit(t, b)
        if nb is not None:
            out.append(t, nb)
    if result_edit:
        res = json.loads((folder / "result.json").read_bytes()); result_edit(res)
        (folder / "result.json").write_bytes(jcs_bytes(res) + b"\n")
    files = sorted(p for p in folder.rglob("*") if p.is_file() and p.name != "SHA256SUMS.txt")
    (folder / "SHA256SUMS.txt").write_text("".join(f"{sha256_hex(p.read_bytes())}  {p.relative_to(folder).as_posix()}\n"
                                                  for p in files), encoding="ascii")


class C8(Base):
    def bundle(self, approve=lambda p: p.approval_token, fee=True, **kw):
        self.build(fee_rate=F("0.0025") if fee else F(0), fee_in_btc=fee, **kw)
        self.engine.check_feasibility("D11R", "3000", "3000")
        self.outcome = self.engine.run(approve)
        self.tmp = Path(tempfile.mkdtemp())
        folder = self.tmp / "bundle"
        write_fixture_bundle(self.engine, self.outcome, folder)
        return folder

    def refuses(self, folder):
        with self.assertRaises(Exception):
            verify_fixture_bundle(folder)

    # ---- baseline dispositions across outcomes
    def test_C1_dispositions_match_milestones(self):
        cases = {"fee_residual": dict(), "exact_flat": dict(fee=False),
                 "buy_declined": dict(approve=lambda p: "NO"),
                 "exit_declined": dict(approve=lambda p: p.approval_token if p.side == "BUY" else "NO"),
                 "partial_buy": dict(fee=False, default=("partial", F(1, 2)))}
        seen = {}
        for name, kw in cases.items():
            folder = self.bundle(**kw)
            r = verify_fixture_bundle(folder)
            seen[name] = (r["disposition"], self.outcome["milestone"])
            self.assertEqual(r["disposition"], self.outcome["milestone"], seen)
        self.__class__.C1 = seen

    # ---- proof omission / residual mapping forgery (re-chained)
    def test_C2_residual_proof_omitted_must_not_validate_dust(self):
        folder = self.bundle()
        def strip(t, b):
            if t == "P21_RESIDUAL":
                for k in ("grid_observation_digest", "reconcile_seq", "quantity_increment"):
                    b.pop(k, None)
            return b
        rechain(folder, strip)
        self.refuses(folder)

    def test_C3_residual_state_inconsistent_with_exposure_must_fail(self):
        folder = self.bundle()
        def lie(t, b):
            if t == "P21_RESIDUAL":
                b["state"] = "ELIGIBLE_RESIDUAL"
            return b
        rechain(folder, lie, lambda r: r["closure"].__setitem__("p21_residual_state", "ELIGIBLE_RESIDUAL"))
        self.refuses(folder)

    def test_C3b_residual_mapping_forgery_without_proof_must_fail(self):
        # F-2: ELIGIBLE_RESIDUAL must map to SELLABLE; a DUST closure with an ELIGIBLE residual is contradictory.
        folder = self.bundle()
        def lie(t, b):
            if t == "P21_RESIDUAL":
                for k in ("grid_observation_digest", "reconcile_seq", "quantity_increment"):
                    b.pop(k, None)
                b["state"] = "ELIGIBLE_RESIDUAL"
            return b
        rechain(folder, lie, lambda r: r["closure"].__setitem__("p21_residual_state", "ELIGIBLE_RESIDUAL"))
        self.refuses(folder)

    # ---- outcome omission / reordering
    def test_C4_terminal_record_dropped_must_not_close(self):
        folder = self.bundle(fee=False)
        state = {"n": 0}
        def drop_exit_terminal(t, b):
            if t == "TERMINAL" and b["side"] == "EXIT":
                return None
            return b
        rechain(folder, drop_exit_terminal)
        try:
            r = verify_fixture_bundle(folder)
        except Exception:
            return
        self.assertEqual(r["disposition"], "UNRESOLVED")

    def test_C5_second_exit_intent_injected_refused(self):
        folder = self.bundle(fee=False)
        def dup(t, b):
            return b
        src = Journal(str(folder / "journal.jsonl"))
        intents = [r for r in src.records if r["type"] == "SEND_INTENT" and r["body"]["request"]["side"] == "sell"]
        extra = dict(intents[0]["body"], coid=intents[0]["body"]["coid"] + "X")
        def inject(t, b, done=[False]):
            return b
        rows = [(r["type"], dict(r["body"])) for r in src.records]
        os.remove(folder / "journal.jsonl"); out = Journal(str(folder / "journal.jsonl"))
        for t, b in rows:
            out.append(t, b)
            if t == "SEND_INTENT" and b is not None and b["request"]["side"] == "sell" and "X" not in b["coid"]:
                out.append("SEND_INTENT", extra)
        rechain(folder, lambda t, b: b)
        self.refuses(folder)

    # ---- Stage D export tamper
    def test_C6_stage_d_tampers(self):
        self.build(); self.engine.check_feasibility("D11R", "3000", "3000")
        out = Path(tempfile.mkdtemp()) / "sd"
        export_stage_d(self.engine.journal, self.engine.raw_assets, out)
        data, man = (out / FILENAME).read_bytes(), (out / MANIFEST).read_text()
        verify_stage_d(data, man)
        self.assertNotIn(b"fixture_binding", data)
        x = json.loads(data)
        def remanifest(obj):
            b = jcs_bytes(obj) + b"\n"; return b, f"{sha256_hex(b)}  {FILENAME}\n"
        muts = {
            "q_plus_grid": lambda o: o["decision"].__setitem__("q", str(F(o["decision"]["q"]) + F("0.000000001"))),
            "m_above_cap": lambda o: o["observation"]["fields"].__setitem__("min_order_size", "0.000050001"),
            "R7_raised": lambda o: o["policy"].__setitem__("max_buy_reservation", "200"),
            "extra_field": lambda o: o["decision"].__setitem__("note", "x"),
            "stale_receipt": lambda o: o["observation"].__setitem__("received_utc_ns",
                                        str(int(o["decision"]["created_ns"]) - 16 * 10**9)),
        }
        for name, mut in muts.items():
            o = json.loads(data); mut(o)
            # forger also repairs every digest it can
            o["public_observation_digest"] = sha256_hex(jcs_bytes(o["observation"]))
            o["decision"]["policy_digest"] = sha256_hex(jcs_bytes(o["policy"]))
            b, m = remanifest(o)
            with self.assertRaises(Exception, msg=name):
                verify_stage_d(b, m)

    def test_C7_bundle_extra_file_or_symlink_refused(self):
        folder = self.bundle(fee=False)
        (folder / "extra.txt").write_text("x")
        self.refuses(folder)

    # ---- OFC-106 independence probes (added for F-4 pin a31158a)
    def test_C9_proof_rebound_to_earlier_reconcile_refused(self):
        folder = self.bundle()
        # the bundle holds a single RECONCILE; bind the proof to a different (non-RECONCILE) earlier record
        def rebind(t, b):
            if t == "P21_RESIDUAL" and "reconcile_seq" in b:
                b["reconcile_seq"] = b["reconcile_seq"] - 1
            return b
        rechain(folder, rebind)
        self.refuses(folder)

    def test_C10_above_grid_inventory_relabelled_dust_refused(self):
        folder = self.bundle(fee=False, approve=lambda p: p.approval_token if p.side == "BUY" else "NO")
        held = str(self.engine.ledger.held_btc)
        def lie(t, b):
            if t == "P21_RESIDUAL":
                b["state"] = "BELOW_QUANTITY_FLOOR"
            if t == "CLOSURE":
                b.update(exposure_state="DUST", position_state="DUST", dust_btc=held)
            return b
        def rlie(r):
            r["closure"].update(exposure_state="DUST", position_state="DUST", dust_btc=held,
                                p21_residual_state="BELOW_QUANTITY_FLOOR")
        rechain(folder, lie, rlie)
        self.refuses(folder)

    def test_C11_proof_without_current_metadata_refused(self):
        folder = self.bundle()
        def drop_last_meta(t, b, state={"n": None}):
            return b
        src = Journal(str(folder / "journal.jsonl"))
        last = max(r["seq"] for r in src.records if r["type"] == "P21_METADATA")
        rows = [(r["type"], dict(r["body"])) for r in src.records]
        os.remove(folder / "journal.jsonl"); out = Journal(str(folder / "journal.jsonl"))
        for i, (t, b) in enumerate(rows):
            if i == last:
                t = "P21_METADATA_REFUSED"; b = dict(b, failure="synthetic")
            out.append(t, b)
        rechain(folder, lambda t, b: b)
        self.refuses(folder)

    def test_C12_dust_quantity_misreported_refused(self):
        folder = self.bundle()
        def lie(t, b):
            if t == "CLOSURE":
                b["dust_btc"] = "0"
            return b
        rechain(folder, lie, lambda r: r["closure"].__setitem__("dust_btc", "0"))
        self.refuses(folder)


if __name__ == "__main__":
    unittest.main(verbosity=2)
