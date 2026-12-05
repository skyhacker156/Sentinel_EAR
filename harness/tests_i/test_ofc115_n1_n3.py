"""OFC-115 (Claude-authored; author execution only): N-1 private provenance separation and N-3 binding constructor.
Offline: replay adapter, synthetic FD-2 domain, stub broker. No transport, credential or order path."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import test_ofc112_f3 as t112
from sl_pt_001.evidence import sha256_hex
from sl_pt_001i import binding
from sl_pt_001i.f3_fixture import AssetReplay, F3FixtureEngine
from sl_pt_001i.ledger import Ledger
from sl_pt_001i.lifecycle import GovernanceRefusal
from sl_pt_001i.p21 import freeze
from sl_pt_001i.p21_closure import verify_fixture_bundle, write_fixture_bundle
from sl_pt_001i.p21_evidence import audit
from test_ofc103_p21 import raw
from helpers import make
from fractions import Fraction

PEER, REQ = "198.51.100.77", "N1-SENTINEL-REQUEST-7f3a"


def remanifest(bundle):
    manifest = bundle / "SHA256SUMS.txt"
    files = sorted(p for p in bundle.rglob("*") if p.is_file() and p != manifest)
    manifest.write_text("".join(f"{sha256_hex(p.read_bytes())}  {p.relative_to(bundle).as_posix()}\n" for p in files))


class N1(t112.Integration):
    def setUp(self):
        super().setUp()
        get = self.adapter.get

        def sentinel_get(stop):
            r = get(stop)
            return SimpleNamespace(**dict(vars(r), peer=(PEER, 443),
                                          headers={"x-request-id": REQ, "content-type": "application/json"}))
        self.adapter.get = sentinel_get

    def bundle(self):
        report = self.renew()
        out = self.engine.run(lambda p: p.approval_token)
        folder = self.folder / "closure"
        write_fixture_bundle(self.engine, out, folder, f3=True)
        return report, folder

    def test_N1_private_fields_only_in_private_store(self):
        report, folder = self.bundle()
        self.assertEqual(verify_fixture_bundle(folder, f3=True)["disposition"], "ROUND_TRIP_COMPLETED")
        public = [report.read_bytes(), (folder / "journal.jsonl").read_bytes(), (folder / "result.json").read_bytes()]
        public += [p.read_bytes() for p in (folder / "raw_assets").iterdir()]
        for data in public:
            self.assertNotIn(PEER.encode(), data)
            self.assertNotIn(REQ.encode(), data)
            self.assertNotIn(b'"record"', data)
        private = b"".join(p.read_bytes() for p in (folder / "provenance").iterdir())
        self.assertIn(PEER.encode(), private)
        self.assertIn(REQ.encode(), private)
        journal = [json.loads(line) for line in (folder / "journal.jsonl").read_text().splitlines()]
        f3 = [r["body"]["observation"]["f3_fixture"] for r in journal if "f3_fixture" in r["body"].get("observation", {})]
        self.assertTrue(f3)
        self.assertTrue(all(set(x) == {"kind", "public"} for x in f3))
        self.assertEqual({p.name for p in (folder / "provenance").iterdir()},
                         {x["public"]["provenance_sha256"] + ".json" for x in f3})

    def test_N1_private_store_tamper_omission_and_absence_refused(self):
        _, folder = self.bundle()
        files = sorted((folder / "provenance").iterdir())
        rec = json.loads(files[0].read_bytes())
        rec["peer_port"] = "444"
        files[0].write_bytes(json.dumps(rec, sort_keys=True, separators=(",", ":")).encode())
        remanifest(folder)
        with self.assertRaisesRegex(ValueError, "private fixture provenance differs"):
            verify_fixture_bundle(folder, f3=True)
        files[0].unlink()
        remanifest(folder)
        with self.assertRaisesRegex(ValueError, "private provenance set differs"):
            verify_fixture_bundle(folder, f3=True)
        with self.assertRaisesRegex(ValueError, "requires the private provenance store"):
            audit(self.engine.journal, self.engine.raw_assets, f3=True)

    def test_N1_journal_carrying_a_private_record_refused(self):
        self.renew()
        row = next(r for r in self.engine.journal.records if "f3_fixture" in r["body"].get("observation", {}))
        body = json.loads(json.dumps(row["body"]))
        digest = body["observation"]["f3_fixture"]["public"]["provenance_sha256"]
        body["observation"]["f3_fixture"]["record"] = self.engine.private_provenance[digest]
        from sl_pt_001i.f3_fixture import verify_observation
        with self.assertRaisesRegex(ValueError, "private record in journal"):
            verify_observation(body, self.engine.raw_assets[body["observation"]["raw_sha256"]], row["seq"], {},
                               self.engine.private_provenance)


for _name in [n for n in vars(t112.Integration) if n.startswith("test_")]:
    setattr(N1, _name, None)                                          # inherited fixture only; not re-run here


class N3(unittest.TestCase):
    """Operational constructor contract (D-F3-1): authority lock + bind_execution at construction; its verifier
    callback before each observation and send. Exercised against the existing FD-2 code with the fixture engine."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        from helpers import bound_domain
        self.account = {"id": "N3-PRIVATE-ACCOUNT"}
        self.home, self.report = bound_domain(self.account["id"], str(self.tmp / "private"))
        self.root = str(self.tmp / "rootA")
        os.makedirs(self.root)

    def engine(self, verifier, account):
        old, broker, clock, market, _ = make()
        adapter = AssetReplay(lambda stop: raw(), clock, clock)
        e = F3FixtureEngine(Ledger(Fraction(0)), old.journal, broker, freeze("3000", "3000", raw()), market,
                            adapter=adapter, binding_check=lambda: not verifier(account), monotonic=clock,
                            d11r=True, execution_fixture=True)
        e.resume_authority()
        return e, adapter, broker

    def test_N3_correct_root_and_account_bind(self):
        verifier = binding.bind_execution(self.home, self.root, self.report, self.account["id"])
        e, adapter, broker = self.engine(verifier, self.account)
        e.renew(self.home, self.report, self.account["id"], self.tmp / "tier", "3000", "3000")
        self.assertEqual(adapter.calls, 1)

    def test_N3_retired_and_mismatched_roots_refused_before_any_engine(self):
        binding.bind_execution(self.home, self.root, self.report, self.account["id"])
        other = str(self.tmp / "rootB")
        os.makedirs(other)
        with self.assertRaises(binding.BindingRefused):              # another root while A is registered
            binding.bind_execution(self.home, other, self.report, self.account["id"])
        reg = binding.load_registry(self.home)
        reg["retired_roots"].append(os.path.realpath(self.root))
        binding.save_registry(self.home, reg)
        with self.assertRaises(binding.BindingRefused):              # retired root cannot regain authority
            binding.bind_execution(self.home, self.root, self.report, self.account["id"])

    def test_N3_account_change_after_construction_blocks_observation_and_send(self):
        verifier = binding.bind_execution(self.home, self.root, self.report, self.account["id"])
        live = dict(self.account)
        e, adapter, broker = self.engine(verifier, live)
        e.renew(self.home, self.report, self.account["id"], self.tmp / "tier", "3000", "3000")
        p = e._proposal("BUY")
        e.record_proposal(p)
        a = e.approve(p, p.approval_token)
        live["id"] = "N3-OTHER-ACCOUNT"                              # broker account now differs from the binding
        calls = adapter.calls
        with self.assertRaises(GovernanceRefusal):
            e._proposal("BUY")
        with self.assertRaises(GovernanceRefusal):
            e.execute(p, a, e.market.quote)
        self.assertEqual(adapter.calls, calls)
        self.assertFalse([c for c in broker.calls if c[0] == "submit"])

    def test_N3_handover_refused_while_authority_lock_held(self):
        binding.bind_execution(self.home, self.root, self.report, self.account["id"])
        lock = binding.acquire_authority(self.home)
        try:
            with self.assertRaises(binding.BindingRefused):
                binding.handover(self.home, self.root, str(self.tmp / "rootC"), "HANDOVER")
        finally:
            binding.release_authority(lock)


if __name__ == "__main__":
    unittest.main()
