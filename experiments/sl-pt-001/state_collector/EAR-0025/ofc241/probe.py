"""Run against candidate with the same fixture imports as ofc240."""
import json
import unittest
from pathlib import Path

import test_preconsumption as C

setUpModule = C.X.setUpModule
tearDownModule = C.X.tearDownModule


class Independent(unittest.TestCase):
    setUp = C.PreConsumption.setUp

    def test_local_binding(self):
        self.prepare()
        path, sha = self.release()
        reg = self.registry()
        receipt = C.BD.file_sha256(self.renewal / C.PP.RENEWAL_FILE)
        original = reg["d11_receipts"].pop(receipt)
        self.assertEqual(original, reg["paper"]["commitment"])
        C.BD.save_registry(self.home, reg)
        self.assert_early_refusal(path, sha, "no registered binding receipt")
        reg["d11_receipts"][receipt] = original
        reg["retired_roots"].append(reg["paper"]["root"])
        C.BD.save_registry(self.home, reg)
        self.assert_early_refusal(path, sha, "retired state root")
        reg["retired_roots"].pop()
        reg["d11_receipts"][receipt] = "0" * 64
        self.assertNotEqual(original, reg["d11_receipts"][receipt])
        C.BD.save_registry(self.home, reg)
        before = self.journal().path
        journal = Path(before).read_bytes()
        rc, msg, calls = self.cli(path, sha)
        print("mismatched receipt:", rc, repr(msg), {k: len(v) for k,v in calls.items()},
              "CLI credential reads:", len(C.Spy.reads), "journal identical:", Path(before).read_bytes() == journal)
        self.assertEqual(calls["consume"], [], "locally contradictory renewal binding spent the release")

    def test_counter_and_boundary(self):
        self.prepare()
        path, _ = self.release()
        rec = json.loads(path.read_bytes())
        records = list(self.journal().records)
        coid = next(r["body"]["coid"] for r in records if r["type"] == "SEND_INTENT")
        records.append({"type":"NOT_SENT", "body":{"coid":coid}, "seq":len(records)})
        st = C.PP.journal_capacity(records)
        self.assertEqual(st["session_entries"], 2)
        self.assertEqual(self.restored(records), {k:st[k] for k in self.restored(records)})
        deadline = C.PP._utc_ns(rec["entry_deadline_utc"])
        self.assertFalse(C.PP.readiness_failures(st,self.policy,rec,deadline-1))
        self.assertIn("R17", str(C.PP.readiness_failures(st,self.policy,rec,deadline)))


for name in dir(C.PreConsumption):
    if name in ("start","setUp") or (not name.startswith(("_","test","assert")) and
                                    name not in dir(unittest.TestCase)) or name == "assert_early_refusal":
        setattr(Independent,name,getattr(C.PreConsumption,name))

if __name__ == "__main__":
    unittest.main()
