"""Append-only, hash-chained ledger (MARKET-002-B-C1 section 7)."""
import hashlib
import json

GENESIS = "0" * 64


def canonical(obj):
    """Canonical JSON: ASCII, sorted keys, no whitespace."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def dec(x, places):
    """Decimal as a fixed-place string; None stays None."""
    if x is None:
        return None
    return format(x, "." + str(places) + "f")


class Ledger:
    def __init__(self):
        self.lines = []
        self.prev = GENESIS

    def append(self, body):
        body = dict(body)
        body["seq"] = len(self.lines)
        body["prev_hash"] = self.prev
        text = canonical(body)
        h = hashlib.sha256((self.prev + "\n" + text).encode("ascii")).hexdigest()
        body["hash"] = h
        self.lines.append(canonical(body))
        self.prev = h
        return body["seq"]

    def text(self):
        return "".join(line + "\n" for line in self.lines)


def verify_chain(lines):
    """Return True if every line's hash and prev_hash link is valid."""
    prev = GENESIS
    for i, line in enumerate(lines):
        obj = json.loads(line)
        h = obj.pop("hash")
        if obj.get("seq") != i or obj.get("prev_hash") != prev:
            return False
        if hashlib.sha256((prev + "\n" + canonical(obj)).encode("ascii")).hexdigest() != h:
            return False
        prev = h
    return True


def placebo_index(et_date, header_seed, seq, n):
    """Reproducible placebo index (MARKET-002-B-C1 section 7)."""
    if n <= 0:
        return None
    d = hashlib.sha256((et_date + "|" + header_seed + "|" + str(seq)).encode("utf-8")).digest()
    return int.from_bytes(d[:8], "big") % n
