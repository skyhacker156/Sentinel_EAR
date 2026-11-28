"""Append-only, hash-chained JSON-lines journal (durable intent and lifecycle evidence).

Each line: {"seq", "prev", "type", "body", "hash"}, hash = SHA-256 of the RFC 8785 canonical form of the other four
fields (reusing sl_pt_001.evidence.jcs). Every append is written, flushed and fsynced before returning, so a
SEND_INTENT is durable before any order request leaves the process. Values are strings / non-negative ints only.
"""
import json, os
from sl_pt_001.evidence import jcs_bytes, sha256_hex

GENESIS = "0" * 64


class JournalError(ValueError):
    pass


class Journal:
    def __init__(self, path):
        self.path = path
        self.records = []
        if os.path.exists(path):
            with open(path, "rb") as f:
                for line in f:
                    if line.strip():
                        self.records.append(json.loads(line))
            self.verify()

    def _h(self, seq, prev, rtype, body):
        return sha256_hex(jcs_bytes({"seq": seq, "prev": prev, "type": rtype, "body": body}))

    def append(self, rtype, body):
        seq = len(self.records)
        prev = self.records[-1]["hash"] if self.records else GENESIS
        rec = {"seq": seq, "prev": prev, "type": rtype, "body": body, "hash": self._h(seq, prev, rtype, body)}
        line = jcs_bytes(rec) + b"\n"
        with open(self.path, "ab") as f:
            f.write(line); f.flush(); os.fsync(f.fileno())
        self.records.append(rec)
        return rec

    def verify(self):
        prev = GENESIS
        for i, r in enumerate(self.records):
            if r["seq"] != i or r["prev"] != prev or r["hash"] != self._h(r["seq"], r["prev"], r["type"], r["body"]):
                raise JournalError(f"journal integrity failure at seq {i}")
            prev = r["hash"]
        return True

    def of_type(self, rtype):
        return [r for r in self.records if r["type"] == rtype]
