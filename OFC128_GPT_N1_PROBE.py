"""GPT-specified independent N-1 probes; synthetic fixture only, no broker/network."""
import json
import unittest
from pathlib import Path
from types import SimpleNamespace
from sl_pt_001.evidence import jcs_bytes, sha256_hex
from sl_pt_001i.journal import Journal
from sl_pt_001i.p21_closure import verify_fixture_bundle, write_fixture_bundle
import test_ofc112_f3 as fixture

PRIVATE_KEYS = {"peer_ip", "peer_port", "response_headers", "tls_leaf_sha256"}
IP = "198.51.100.213"
PORT = 54321
REQUEST = "GPT-N1-REQUEST-9d8f"
DATE = "Tue, 07 Jul 2026 01:23:45 GMT"
CONTENT = "application/json; marker=GPT-N1-CONTENT-9d8f"
LEAF = "e9" * 32

def remanifest(folder):
    m = folder / "SHA256SUMS.txt"
    files = sorted(p for p in folder.rglob("*") if p.is_file() and p != m)
    m.write_text("".join(f"{sha256_hex(p.read_bytes())}  {p.relative_to(folder).as_posix()}\n" for p in files), encoding="ascii")

def keys(value):
    if isinstance(value, dict):
        return set(value) | set().union(*(keys(v) for v in value.values()))
    if isinstance(value, list):
        return set().union(*(keys(v) for v in value))
    return set()

class Probe(fixture.Integration):
    def bundle(self):
        get = self.adapter.get
        def marked(stop):
            r = get(stop)
            return SimpleNamespace(**dict(vars(r), peer=(IP, PORT),
                tls_leaf_sha256=LEAF, headers={"content-type": CONTENT, "date": DATE, "x-request-id": REQUEST}))
        self.adapter.get = marked
        report = self.renew()
        result = self.engine.run(lambda p: p.approval_token)
        folder = self.folder / "gpt-closure"
        write_fixture_bundle(self.engine, result, folder, f3=True)
        self.assertEqual(verify_fixture_bundle(folder, f3=True)["disposition"], "ROUND_TRIP_COMPLETED")
        return report, folder

    def test_gpt_private_projection(self):
        report, folder = self.bundle()
        public = [json.loads(report.read_bytes()), json.loads((folder/"result.json").read_bytes())]
        public.extend(json.loads(line) for line in (folder/"journal.jsonl").read_bytes().splitlines())
        public.extend(json.loads(p.read_bytes()) for p in (folder/"raw_assets").iterdir())
        for value in public:
            self.assertFalse(keys(value) & PRIVATE_KEYS)
            for sentinel in (IP, str(PORT), REQUEST, DATE, CONTENT, LEAF):
                self.assertNotIn(json.dumps(sentinel).encode(), json.dumps(value, ensure_ascii=True).encode())
        for p in (folder/"provenance").iterdir():
            record = json.loads(p.read_bytes())
            self.assertEqual(record["peer_ip"], IP)
            self.assertEqual(record["peer_port"], str(PORT))
            self.assertEqual(record["tls_leaf_sha256"], LEAF)
            self.assertEqual(record["response_headers"], {"content-type": CONTENT, "date": DATE, "x-request-id": REQUEST})

    def test_gpt_extra_private_record_refused(self):
        _, folder = self.bundle()
        payload = jcs_bytes({"extra": "not referenced by journal"})
        (folder/"provenance"/(sha256_hex(payload)+".json")).write_bytes(payload)
        remanifest(folder)
        with self.assertRaisesRegex(ValueError, "private provenance set differs"):
            verify_fixture_bundle(folder, f3=True)

    def test_gpt_rechained_inline_record_refused(self):
        _, folder = self.bundle()
        path = folder/"journal.jsonl"
        rows = [json.loads(line) for line in path.read_bytes().splitlines()]
        target = next(r for r in rows if "f3_fixture" in r["body"].get("observation", {}))
        item = target["body"]["observation"]["f3_fixture"]
        item["record"] = json.loads((folder/"provenance"/(item["public"]["provenance_sha256"]+".json")).read_bytes())
        path.unlink()
        rewritten = Journal(str(path))
        for row in rows:
            rewritten.append(row["type"], row["body"])
        rewritten.verify()
        remanifest(folder)
        with self.assertRaisesRegex(ValueError, "private record in journal"):
            verify_fixture_bundle(folder, f3=True)

for name in vars(fixture.Integration):
    if name.startswith("test_"):
        setattr(Probe, name, None)

if __name__ == "__main__":
    unittest.main(verbosity=2)
