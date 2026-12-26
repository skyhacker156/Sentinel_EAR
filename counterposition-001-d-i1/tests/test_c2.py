"""E1-C2: the acquisition summary is read once, authenticated on those bytes, and carried into the evaluation."""
import hashlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_c1 as T  # noqa: E402  (its fixtures; it also blocks the network)

M, I, R, CODE = T.M, T.I, T.R, T.CODE
SUMMARY, LOG = "INTEGRITY_SUMMARY.json", "REQUEST_LOG.jsonl"
ALL = ("raw", LOG, SUMMARY)


def pages(n, volume):
    """n pages a month, tokens reused every month, and a volume that marks which acquisition a page belongs to."""
    def rule(month, token, _):
        rows = [r.replace('"v":11', '"v":%d' % volume) for r in T.OPEN[month]]
        i, size = int((token or "t0")[1:]), -(-len(rows) // n)
        return 200, T.page(rows[i * size:(i + 1) * size], "t%d" % (i + 1) if i + 1 < n else None)
    return T.Dummy(rule)


class Substitution(T.Base):
    """A is authorized with 108 requests. B, a genuine passing acquisition, is put in its place."""

    def setUp(self):
        super().setUp()
        self.other = tempfile.mkdtemp()
        self.real = M.preflight, M.consume

    def tearDown(self):
        M.preflight, M.consume = self.real
        M.__dict__.pop("open", None)
        super().tearDown()
        shutil.rmtree(self.other)

    def prepare(self, b_pages):
        a, self.base = self.base, self.other
        self.assertEqual(self.acquire(pages(b_pages, 12))[1]["integrity"]["counts"]["requests"], 108 * b_pages)
        self.base = a
        self.assertEqual(self.acquire(pages(1, 11))[1]["integrity"]["counts"]["requests"], 108)
        self.permit("E4")
        self.pin = self.read("E4_AUTHORIZATION.txt")

    def swap(self, names=ALL):
        for n in names:
            src, dst = os.path.join(self.other, n), self.path(n)
            if os.path.isdir(src):
                shutil.rmtree(dst)
                shutil.copytree(src, dst)
            else:
                shutil.copy(src, dst)

    def hook_reads(self, after, names):
        """Swap once the summary has been read `after` times. Returns the list of reads."""
        reads = []

        def opener(path, mode="r", *a, **kw):
            if os.path.basename(str(path)) != SUMMARY or "r" not in mode:
                return io.open(path, mode, *a, **kw)
            with io.open(path, "rb") as f:
                data = f.read()
            reads.append(1)
            if len(reads) == after:
                self.swap(names)
            return io.BytesIO(data) if "b" in mode else io.StringIO(data.decode("ascii"))
        M.open = opener
        return reads

    def hook_after(self, which, names):
        gate, lock = self.real

        def preflight(*a):
            out = gate(*a)
            self.swap(names)
            return out

        def consume(*a):
            lock(*a)
            self.swap(names)
        if which == "gate":
            M.preflight = preflight
        else:
            M.consume = consume

    def go(self):
        return M.run_evaluate(self.base, CODE, "SYNTHETIC", lambda: CODE)

    def refused_unspent(self):
        self.assertRaises(M.Refused, self.go)
        for n in ("E4.lock", "REPORT.json", "REPORT.sha256"):
            self.assertFalse(os.path.exists(self.path(n)), n)
        self.assertEqual(self.read("E4_AUTHORIZATION.txt"), self.pin)

    def void_and_spent(self):
        rc, d, _ = self.go()
        self.assertEqual((rc, d["row"], d["class"], d["cause"]), (11, "A4", "VOID", "CUSTODY_BROKEN"))
        rep = json.loads(self.read("REPORT.json"))
        self.assertIsNone(rep["results"])                       # nothing from B is reported
        self.assertIsNone(rep["integrity"])
        a_log = hashlib.sha256(self.a_log).hexdigest()
        self.assertEqual(rep["custody"], {"request_log_sha256": a_log, "request_log_records": 216})      # A's record: 108 sent, 108 received
        M.preflight, M.consume = self.real
        M.__dict__.pop("open", None)
        self.assertRaises(M.Refused, self.go)                   # no second attempt
        self.assertRaises(M.Refused, M.consume, self.base, "E4", CODE)

    def each(self, body):
        for b_pages in (2, 1):                                  # 108 -> 216 requests, and 108 -> 108
            with self.subTest(b_pages=b_pages):
                self.prepare(b_pages)
                self.a_log = self.read(LOG)
                body()
                self.tearDown()
                self.setUp()

    def test_replaced_before_the_gate(self):
        def body():
            self.swap()
            self.refused_unspent()
        self.each(body)

    def test_first_read_boundary(self):
        """Between hashing and parsing. In C1 this evaluated B."""
        def body():
            reads = self.hook_reads(1, ALL)
            self.refused_unspent()
            self.assertEqual(len(reads), 1)
        self.each(body)

    def test_second_read_boundary(self):
        """Between the gate and the evaluator's use of the summary. In C1 this evaluated B."""
        def body():
            self.hook_after("gate", ALL)
            self.void_and_spent()
        self.each(body)

    def test_after_the_lock(self):
        def body():
            self.hook_after("lock", ALL)
            self.void_and_spent()
        self.each(body)

    def test_partial_replacements(self):
        def body():
            for names in (("raw",), (LOG,), ("raw", LOG)):      # before the gate: refused, and the originals still work
                keep = tempfile.mkdtemp()
                shutil.copytree(self.path("raw"), os.path.join(keep, "raw"))
                shutil.copy(self.path(LOG), keep)
                self.swap(names)
                self.refused_unspent()
                shutil.rmtree(self.path("raw"))
                shutil.copytree(os.path.join(keep, "raw"), self.path("raw"))
                shutil.copy(os.path.join(keep, LOG), self.path(LOG))
                shutil.rmtree(keep)
            self.real[0](self.base, "E4", CODE)
        self.each(body)
        for names in (("raw",), (LOG,), ("raw", LOG)):          # after it: VOID
            def body():
                self.hook_after("gate", names)
                self.void_and_spent()
            self.each(body)

    def test_replacing_only_the_summary_cannot_reach_the_evaluation(self):
        """Log and pages are still A's, so A is what is evaluated, under A's record."""
        def body():
            self.hook_after("gate", (SUMMARY,))
            rc, d, _ = self.go()
            rep = json.loads(self.read("REPORT.json"))
            self.assertEqual((rc, d["row"], rep["integrity"]["counts"]["requests"]), (0, "B1", 108))
            self.assertEqual(rep["custody"]["request_log_sha256"], hashlib.sha256(self.a_log).hexdigest())
        self.each(body)

    def test_summary_is_opened_once(self):
        self.prepare(1)
        reads = self.hook_reads(0, ())
        self.assertEqual(self.go()[0], 0)
        self.assertEqual(len(reads), 1)

    def test_removed_after_the_gate(self):
        for name in (LOG, "raw"):
            self.prepare(1)
            self.a_log = self.read(LOG)
            gate = self.real[0]

            def preflight(*a):
                out = gate(*a)
                p = self.path(name)
                shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
                return out
            M.preflight = preflight
            self.void_and_spent()
            self.tearDown()
            self.setUp()

    def test_integrity_must_equal_the_authorized_result(self):
        """Even with authentic bytes, a recheck that disagrees with the carried summary is not evaluated."""
        self.prepare(1)
        self.a_log = self.read(LOG)
        real = I.check

        def other(*a):
            s, table = real(*a)
            return dict(s, counts=dict(s["counts"], requests=216)), table
        try:
            I.check = other
            self.void_and_spent()
        finally:
            I.check = real


class Summary(T.Base):
    """The authenticated bytes are also validated."""

    def test_malformed_summaries_are_refused_even_if_authorized(self):
        self.acquire(T.Dummy())
        good = json.loads(self.read(SUMMARY))
        text = json.dumps(good)
        extra = dict(good, note=1)
        short = {k: v for k, v in good.items() if k != "custody"}
        bad_digest = dict(good, custody=dict(good["custody"], request_log_sha256="zz"))
        for data in (b"", b"[]", b"not json", text.replace('"PASS"', "NaN", 1).encode(), json.dumps(extra).encode(), json.dumps(short).encode(),
                     json.dumps(bad_digest).encode(), text.encode("utf-16"), ('{"schema":"x",' + text[1:]).encode()):
            self.write(data, SUMMARY)
            self.permit("E4")
            with self.assertRaises(M.Refused) as c:
                M.preflight(self.base, "E4", CODE)
            self.assertIn("malformed", str(c.exception))
        self.write(text.encode(), SUMMARY)
        self.permit("E4")
        self.assertEqual(M.preflight(self.base, "E4", CODE), good)          # what the gate returns is what was authorized
        os.remove(self.path(SUMMARY))
        self.assertRaises(M.Refused, M.preflight, self.base, "E4", CODE)

    def test_pages_match(self):
        self.acquire(T.Dummy())
        raw, log = self.path("raw"), I.read_log(self.path(LOG))
        self.assertTrue(I.pages_match(raw, log))
        self.assertFalse(I.pages_match(raw, [r for r in log if r["e"] == "SEND"]))
        os.remove(self.path("raw", "2024-12", "bars_p001.json"))
        self.assertFalse(I.pages_match(raw, log))


if __name__ == "__main__":
    unittest.main(verbosity=1)
