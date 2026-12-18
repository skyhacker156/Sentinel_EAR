"""MARKET-004-I synthetic tests (no network, no credentials). Run: py -3.12 -m unittest -v market002.test_hist"""
import gzip
import json
import os
import shutil
import tempfile
import unittest
import urllib.parse
from datetime import date, datetime, timedelta, timezone
from unittest import mock

from . import fixtures as F
from . import hist, hist_run, report
from .engine import ELL, Replay, S, at

D = date(2026, 12, 14)
KEYS = {"APCA_API_KEY_ID": "TESTKEYID0000", "APCA_API_SECRET_KEY": "TESTSECRET0000"}
NOW = datetime(2026, 12, 17, 23, 0, tzinfo=timezone.utc)


def to_rfc3339(local_us, d=D):
    off = hist.et_offset_hours(d)
    mid = datetime(d.year, d.month, d.day, tzinfo=timezone(timedelta(hours=off)))
    ns = int(mid.timestamp()) * 10 ** 9 + local_us * 1000 + 7       # +7 ns: sub-microsecond precision kept
    sec, frac = divmod(ns, 10 ** 9)
    return datetime.fromtimestamp(sec, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S") + ".%09dZ" % frac


def alpaca_records(fx):
    """Convert synthetic engine frames into Alpaca historical record shape."""
    out = {"quotes": {}, "trades": {}}
    for t, msgs in fx.frames:
        for m in msgs:
            if m["T"] == "q":
                out["quotes"].setdefault(m["S"], []).append(
                    {"t": to_rfc3339(t), "ax": "V", "ap": m["ap"], "as": 1, "bx": "V", "bp": m["bp"], "bs": 1,
                     "c": ["R"], "z": "C"})
            elif m["T"] == "t":
                out["trades"].setdefault(m["S"], []).append(
                    {"t": to_rfc3339(t), "x": "V", "p": m["p"], "s": m["s"], "c": ["@"], "i": m["i"], "z": "C"})
    return out


class FakeAlpaca:
    """Paged multi-symbol responses sorted by symbol then time; one transient 429."""

    def __init__(self, recs, page=4000):
        self.recs, self.page, self.calls, self.urls, self.fail_once = recs, page, 0, [], True

    def __call__(self, url, headers):
        self.calls += 1
        self.urls.append(url)
        assert headers["APCA-API-KEY-ID"] == KEYS["APCA_API_KEY_ID"]
        if self.fail_once:
            self.fail_once = False
            return 429, b""
        u = urllib.parse.urlparse(url)
        assert u.hostname == hist.DATA_HOST and u.scheme == "https"
        kind = u.path.rsplit("/", 1)[1]
        q = urllib.parse.parse_qs(u.query)
        assert q["feed"] == ["iex"] and q["limit"] == ["10000"]
        flat = [(s, it) for s in sorted(self.recs[kind]) for it in self.recs[kind][s]]
        start = int(q.get("page_token", ["0"])[0])
        chunk = flat[start:start + self.page]
        body = {kind: {}}
        for s, it in chunk:
            body[kind].setdefault(s, []).append(it)
        nxt = start + self.page
        body["next_page_token"] = str(nxt) if nxt < len(flat) else None
        return 200, json.dumps(body).encode()


def make_archive(tmp, fx=None):
    fx = fx or F.example1()
    fake = FakeAlpaca(alpaca_records(fx))
    arch = os.path.join(tmp, "arch")
    with mock.patch.dict(os.environ, KEYS):
        seal = hist.fetch_session(D, arch, transport=fake, sleep=lambda s: None, now=NOW,
                                  symbols=tuple(sorted(fx.symbols)))
    return arch, seal, fake


class Time(unittest.TestCase):
    def test_dst(self):
        self.assertEqual(hist.et_offset_hours(date(2026, 12, 14)), -5)
        self.assertEqual(hist.et_offset_hours(date(2026, 7, 1)), -4)
        self.assertEqual(hist.et_offset_hours(date(2026, 3, 7)), -5)
        self.assertEqual(hist.et_offset_hours(date(2026, 3, 8)), -4)     # second Sunday of March 2026
        self.assertEqual(hist.et_offset_hours(date(2026, 11, 1)), -5)    # first Sunday of November 2026
        self.assertEqual(hist.et_to_utc_z(date(2026, 7, 1), 9, 0), "2026-07-01T13:00:00Z")
        self.assertEqual(hist.et_to_utc_z(date(2026, 12, 14), 9, 0), "2026-12-14T14:00:00Z")

    def test_rfc3339_precision(self):
        base = hist.rfc3339_ns("2026-12-14T15:05:14Z")
        self.assertEqual(hist.rfc3339_ns("2026-12-14T15:05:14.123456789Z") - base, 123456789)
        self.assertEqual(hist.rfc3339_ns("2026-12-14T15:05:14.1Z") - base, 100000000)
        self.assertEqual(hist.rfc3339_ns("2026-12-14T10:05:14.5-05:00") - base, 500000000)
        with self.assertRaises(ValueError):
            hist.rfc3339_ns("2026-12-14 15:05:14")

    def test_local_us(self):
        ns = hist.rfc3339_ns("2026-12-14T15:05:14.123456789Z")
        self.assertEqual(hist.local_us(ns, D), at(10, 5, 14) + 123456)


class Acquisition(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_complete_pagination_and_retry(self):
        fx = F.example1()
        recs = alpaca_records(fx)
        arch, seal, fake = make_archive(self.tmp, fx)
        m = hist.verify_archive(arch)
        n_q = sum(len(v) for v in recs["quotes"].values())
        n_t = sum(len(v) for v in recs["trades"].values())
        pages = (-(-n_q // 4000)) + (-(-n_t // 4000))
        self.assertEqual(len(m["files"]), pages)
        self.assertEqual(fake.calls, pages + 1)                    # one transient 429 retried
        _, loaded = hist.load_records(arch)
        self.assertEqual(len(loaded), n_q + n_t)

    def test_keys_never_stored(self):
        arch, _, fake = make_archive(self.tmp)
        for n in os.listdir(arch):
            blob = open(os.path.join(arch, n), "rb").read()
            blob = gzip.decompress(blob) if n.endswith(".gz") else blob
            for v in KEYS.values():
                self.assertNotIn(v.encode(), blob)
        self.assertTrue(all(v not in u for u in fake.urls for v in KEYS.values()))

    def test_missing_keys_refused(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(SystemExit):
                hist.fetch_session(D, os.path.join(self.tmp, "a"), transport=FakeAlpaca({}), sleep=lambda s: None,
                                   now=NOW)

    def test_recent_window_refused(self):
        with mock.patch.dict(os.environ, KEYS):
            with self.assertRaises(SystemExit):
                hist.fetch_session(D, os.path.join(self.tmp, "a"), transport=FakeAlpaca({}), sleep=lambda s: None,
                                   now=datetime(2026, 12, 14, 21, 10, tzinfo=timezone.utc))

    def test_nonempty_archive_refused(self):
        os.makedirs(os.path.join(self.tmp, "a"))
        open(os.path.join(self.tmp, "a", "x"), "w").close()
        with mock.patch.dict(os.environ, KEYS):
            with self.assertRaises(SystemExit):
                hist.fetch_session(D, os.path.join(self.tmp, "a"), transport=FakeAlpaca({}), sleep=lambda s: None,
                                   now=NOW)

    def test_only_market_data_host(self):
        src = open(hist.__file__, encoding="utf-8").read()
        self.assertNotIn("api.alpaca.markets", src.replace("data.alpaca.markets", ""))
        self.assertNotIn("/v2/orders", src)

    def test_seal_deterministic_and_tamper(self):
        a1, s1, _ = make_archive(self.tmp)
        tmp2 = tempfile.mkdtemp()
        try:
            _, s2, _ = make_archive(tmp2)
            self.assertEqual(s1, s2)
        finally:
            shutil.rmtree(tmp2)
        name = sorted(n for n in os.listdir(a1) if n.endswith(".gz"))[0]
        p = os.path.join(a1, name)
        data = bytearray(open(p, "rb").read())
        data[-5] ^= 1
        open(p, "wb").write(bytes(data))
        with self.assertRaises(ValueError):
            hist.verify_archive(a1)

    def test_extra_file_detected(self):
        arch, _, _ = make_archive(self.tmp)
        open(os.path.join(arch, "trades_99999.json.gz"), "wb").write(gzip.compress(b"{}", mtime=0))
        with self.assertRaises(ValueError):
            hist.verify_archive(arch)


class Adapter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.arch, cls.seal, _ = make_archive(cls.tmp)
        cls.hfx = hist.HistFixture(cls.arch)
        cls.hrp = Replay(cls.hfx).run(end=at(10, 13))
        cls.srp = Replay(F.example1()).run()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def test_chronological_merge(self):
        _, recs = hist.load_records(self.arch)
        keys = [(r["t_ns"], 0 if r["kind"] == "quotes" else 1, r["S"]) for r in recs]
        self.assertEqual(keys, sorted(keys))
        self.assertTrue(all(a[0] < b[0] for a, b in zip(self.hfx.frames, self.hfx.frames[1:])))

    def test_original_precision_preserved(self):
        r = hist.load_records(self.arch)[1][0]
        self.assertTrue(r["t_str"].endswith("007Z"))
        self.assertEqual(r["t_ns"] % 1000, 7)

    def test_replay_equivalent_to_synthetic(self):
        p = at(10, 5, 14)
        for n in self.srp.syms:
            a, b = self.srp.score_log[(p, n)], self.hrp.score_log[(p, n)]
            self.assertEqual(a["eligible"], b["eligible"])
            if a["eligible"]:
                self.assertAlmostEqual(a["s_a"], b["s_a"], places=9)
                self.assertAlmostEqual(a["dr"], b["dr"], places=9)
        pick = lambda rp: [(json.loads(x)["time"], json.loads(x)["arm"], json.loads(x)["symbol"])
                           for x in rp.ledger.lines if '"ALERT"' in x]
        self.assertEqual(pick(self.srp), pick(self.hrp))

    def test_classification(self):
        rep = report.session_report(self.hrp)
        self.assertTrue(rep["retrospective"])
        self.assertFalse(rep["synthetic"])
        self.assertEqual(rep["archive_seal"], self.seal)
        g = report.comparative_report([rep], "RETAIN-REMOVE", "M", ell=ELL)
        self.assertEqual(g["status"], "RETROSPECTIVE_EXPLORATORY")
        self.assertNotIn("D", g)
        self.assertIn("RETROSPECTIVE", g["diagnostic"]["label"])

    def test_cadence_and_eligibility_metrics(self):
        cad = hist.quote_cadence(self.hrp, at(10, 5), at(10, 12))
        self.assertTrue(all(v == 1.0 for v in cad.values()))
        el = hist.eligibility_share(self.hrp, at(10, 5), at(10, 6))
        self.assertEqual(el["W"], 1.0)


class Runner(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.arch, self.seal, _ = make_archive(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_ell_required(self):
        with self.assertRaises(SystemExit):
            hist_run.main(["replay", "--archive", self.arch, "--out", os.path.join(self.tmp, "o")])
        with self.assertRaises(SystemExit):
            hist_run.main(["replay", "--archive", self.arch, "--out", os.path.join(self.tmp, "o"), "--ell", "45"])

    def test_replay_report_and_binding(self):
        out = os.path.join(self.tmp, "o")
        rp, rep = hist_run.replay(self.arch, out, 30)
        self.assertEqual(rep["classification"], "RETROSPECTIVE_EXPLORATORY")
        self.assertEqual(rep["selected_ell_s"], 30)
        self.assertTrue(all(g["status"] == "RETROSPECTIVE_EXPLORATORY" for g in rep["gate"]))
        for k in ("records", "frames", "derive_s", "archive_bytes", "ledger_bytes"):
            self.assertIn(k, rep["resources"])
        self.assertTrue(hist_run.verify_binding(self.arch, out)[0])
        p = os.path.join(out, "ledger.jsonl")
        lines = open(p).read().splitlines()
        lines[2] = lines[2].replace('"rank":2', '"rank":3')
        open(p, "w", newline="\n").write("\n".join(lines) + "\n")
        self.assertFalse(hist_run.verify_binding(self.arch, out)[0])

    def test_ell_row_required_in_gate(self):
        rep = report.session_report(Replay(F.example1()).run())
        rep["synthetic"] = False
        del rep["pairs"][0]["ell_s"]
        self.assertEqual(report.comparative_report([rep], "RETAIN-REMOVE", "M", ell=ELL)["status"], "STOP")

    def test_ell_argument_required(self):
        with self.assertRaises(TypeError):
            report.comparative_report([], "RETAIN-REMOVE")
        with self.assertRaises(ValueError):
            report.comparative_report([], "RETAIN-REMOVE", ell=45 * S)

    def test_missing_retrospective_flag_stops(self):
        rep = report.session_report(Replay(F.example1()).run())
        rep["synthetic"] = False
        del rep["retrospective"]
        self.assertEqual(report.comparative_report([rep], "RETAIN-REMOVE", "M", ell=ELL)["status"], "STOP")


class BindingMutations(unittest.TestCase):
    """MARKET-004-I-C1: report semantics bound to sealed evidence and run configuration."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        # Example 3: REVERSE's SA differs between l = 30 (1) and l = 60 (0), so the two latencies derive
        # different reports and a relabelled latency cannot be made consistent.
        cls.arch, cls.seal, _ = make_archive(cls.tmp, F.example3())
        cls.out30 = os.path.join(cls.tmp, "o30")
        hist_run.replay(cls.arch, cls.out30, 30)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def mutated(self, fn):
        d = tempfile.mkdtemp(dir=self.tmp)
        out = os.path.join(d, "o")
        shutil.copytree(self.out30, out)
        p = os.path.join(out, "report.json")
        rep = json.load(open(p))
        fn(rep)
        open(p, "w", newline="\n").write(json.dumps(rep, sort_keys=True, indent=1) + "\n")
        return hist_run.verify_binding(self.arch, out)

    def assertRejected(self, fn):
        ok, why = self.mutated(fn)
        self.assertFalse(ok)
        self.assertTrue(why)

    def test_untouched_accepted(self):
        self.assertEqual(hist_run.verify_binding(self.arch, self.out30), (True, []))

    def test_ell_30_to_60(self):
        self.assertRejected(lambda r: r.update(selected_ell_s=60))

    def test_ell_and_gate_rows_to_60(self):
        def f(r):
            r["selected_ell_s"] = 60
            for g in r["gate"]:
                g["ell_s"] = 60
        self.assertRejected(f)

    def test_ell_invalid(self):
        self.assertRejected(lambda r: r.update(selected_ell_s=45))

    def test_retrospective_false(self):
        self.assertRejected(lambda r: r.update(retrospective=False))

    def test_synthetic_true(self):
        self.assertRejected(lambda r: r.update(synthetic=True))

    def test_classification_prospective(self):
        self.assertRejected(lambda r: r.update(classification="PROSPECTIVE"))

    def test_gate_status_changed(self):
        self.assertRejected(lambda r: r["gate"][0].update(status="REPORTABLE"))

    def test_assumptions_changed(self):
        self.assertRejected(lambda r: r.update(assumptions=r["assumptions"][1:]))

    def test_derived_result_changed(self):
        self.assertRejected(lambda r: r["pairs"][0].update(concordant=r["pairs"][0]["concordant"] + 1))

    def test_cadence_changed(self):
        self.assertRejected(lambda r: r["quote_cadence_fresh_share"].update(Q=0.5))

    def test_provenance_changed(self):
        self.assertRejected(lambda r: r.update(archive_seal="0" * 64))
        self.assertRejected(lambda r: r["binding"].update(ledger_sha256="0" * 64))
        self.assertRejected(lambda r: r.update(session_id="f" * 64))

    def test_added_field_rejected(self):
        self.assertRejected(lambda r: r.update(validated=True))

    def test_resources_are_unbound(self):
        ok, _ = self.mutated(lambda r: r["resources"].update(derive_s=999))
        self.assertTrue(ok)          # documented: run observations are not source-verifiable

    def test_relabel_accepted_only_if_identical_to_genuine_derivation(self):
        # A report is accepted only when it equals a fresh derivation at its stated latency. Here the
        # l = 60 derivation differs, so a relabelled l = 30 report is rejected even with gate rows edited.
        out60 = os.path.join(self.tmp, "o60b")
        hist_run.replay(self.arch, out60, 60)
        r30 = json.load(open(os.path.join(self.out30, "report.json")))
        r60 = json.load(open(os.path.join(out60, "report.json")))
        strip = lambda r: {k: v for k, v in r.items() if k not in ("resources", "selected_ell_s", "gate")}
        self.assertEqual(strip(r30), strip(r60))                    # same ledger and session content
        self.assertNotEqual([dict(g, ell_s=60) for g in r30["gate"]], r60["gate"])   # relabel != genuine l=60

    def test_genuine_ell60_run_accepted(self):
        out60 = os.path.join(self.tmp, "o60")
        hist_run.replay(self.arch, out60, 60)
        self.assertEqual(hist_run.verify_binding(self.arch, out60), (True, []))

    def test_tampered_archive_rejected(self):
        d = tempfile.mkdtemp(dir=self.tmp)
        arch = os.path.join(d, "a")
        shutil.copytree(self.arch, arch)
        m = json.load(open(os.path.join(arch, "MANIFEST.json")))
        m["symbols"] = m["symbols"][:-1]
        open(os.path.join(arch, "MANIFEST.json"), "w").write(json.dumps(m))
        ok, why = hist_run.verify_binding(arch, self.out30)
        self.assertFalse(ok)
        self.assertTrue(why[0].startswith("archive"))


if __name__ == "__main__":
    unittest.main()
