"""MARKET-004-I historical IEX acquisition, sealed raw archive and chronological replay adapter.

Retrospective exploratory only. Contacts data.alpaca.markets only (market data); no trading endpoints exist
in this module. Keys are read from environment variables at call time and are never logged or stored.
Python 3.12 standard library only.
"""
import gzip
import hashlib
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone

from .engine import S, at

DATA_HOST = "data.alpaca.markets"
UNIVERSE = ("AAPL", "AMD", "AMZN", "IWM", "META", "MSFT", "NVDA", "QQQ", "SPY", "TSLA")   # MARKET-004-A, frozen
KINDS = ("quotes", "trades")
PAGE_LIMIT = 10000
MIN_INTERVAL = 60.0 / 190.0          # stay under 200 calls/min
WINDOW = ((9, 0), (16, 5))           # ET fetch window
ASSUMPTIONS = ["receipt time = exchange timestamp (truncated to microseconds)",
               "all trade conditions counted (B3 unresolved)", "halts unmodelled (no status messages)",
               "post-revision tape (corrections/cancels already applied)", "IEX feed only",
               "retrospective exploratory: excluded from the prospective reliability gate"]


# --- time -----------------------------------------------------------------------------------------

def _nth_sunday(y, m, n):
    d = date(y, m, 1)
    d += timedelta(days=(6 - d.weekday()) % 7)
    return d + timedelta(weeks=n - 1)


def et_offset_hours(d):
    """US Eastern offset for a calendar date (DST second Sunday of March to first Sunday of November)."""
    return -4 if _nth_sunday(d.year, 3, 2) <= d < _nth_sunday(d.year, 11, 1) else -5


def et_to_utc_z(d, hh, mm):
    off = et_offset_hours(d)
    t = datetime(d.year, d.month, d.day, hh, mm, tzinfo=timezone(timedelta(hours=off)))
    return t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def rfc3339_ns(s):
    """RFC-3339 'YYYY-MM-DDTHH:MM:SS[.fffffffff]Z' (or +00:00) to integer nanoseconds since the epoch."""
    if s.endswith("Z"):
        body, off = s[:-1], 0
    elif len(s) > 6 and s[-6] in "+-" and s[-3] == ":":
        body = s[:-6]
        off = (1 if s[-6] == "+" else -1) * (int(s[-5:-3]) * 3600 + int(s[-2:]) * 60)
    else:
        raise ValueError("unsupported timestamp: %r" % s)
    main, _, frac = body.partition(".")
    if frac and not frac.isdigit():
        raise ValueError("bad fraction: %r" % s)
    dt = datetime.strptime(main, "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
    ns = int((frac + "000000000")[:9]) if frac else 0
    return (int(dt.timestamp()) - off) * 1_000_000_000 + ns


def local_us(ns, d):
    """Epoch nanoseconds to engine microseconds since ET midnight of date d (truncation)."""
    midnight = datetime(d.year, d.month, d.day, tzinfo=timezone(timedelta(hours=et_offset_hours(d))))
    return ns // 1000 - int(midnight.timestamp()) * S


# --- acquisition -----------------------------------------------------------------------------------

def _keys():
    k, s = os.environ.get("APCA_API_KEY_ID"), os.environ.get("APCA_API_SECRET_KEY")
    if not k or not s:
        raise SystemExit("set APCA_API_KEY_ID and APCA_API_SECRET_KEY in the environment (never in files)")
    return k, s


def urllib_transport(url, headers):
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read()
        if r.headers.get("Content-Encoding") == "gzip":
            raw = gzip.decompress(raw)
        return r.status, raw


def fetch_session(d, out_dir, transport=urllib_transport, sleep=time.sleep, now=None, symbols=UNIVERSE):
    """Fetch all IEX quote and trade pages for date d into out_dir (must be new or empty). Returns the seal."""
    now = now or datetime.now(timezone.utc)
    start, end = et_to_utc_z(d, *WINDOW[0]), et_to_utc_z(d, *WINDOW[1])
    if datetime.strptime(end, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc) > now - timedelta(minutes=16):
        raise SystemExit("refusing: session window ends within 16 minutes of now")
    os.makedirs(out_dir, exist_ok=True)
    if os.listdir(out_dir):
        raise SystemExit("refusing: archive directory is not empty: " + out_dir)
    key, secret = _keys()
    headers = {"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": secret, "Accept-Encoding": "gzip"}
    last = [0.0]
    files = []
    for kind in KINDS:
        token, page = None, 0
        while True:
            params = {"symbols": ",".join(symbols), "start": start, "end": end, "feed": "iex",
                      "limit": PAGE_LIMIT, "sort": "asc"}
            if token:
                params["page_token"] = token
            url = "https://%s/v2/stocks/%s?%s" % (DATA_HOST, kind, urllib.parse.urlencode(params))
            assert urllib.parse.urlparse(url).hostname == DATA_HOST
            for attempt in range(6):
                wait = MIN_INTERVAL - (time.monotonic() - last[0])
                if wait > 0:
                    sleep(wait)
                last[0] = time.monotonic()
                try:
                    status, raw = transport(url, headers)
                except urllib.error.HTTPError as e:
                    status, raw = e.code, b""
                if status == 200:
                    break
                if status in (429, 500, 502, 503, 504):
                    sleep(min(60, 2 ** attempt))
                    continue
                raise SystemExit("HTTP %d for %s page %d" % (status, kind, page))
            else:
                raise SystemExit("retries exhausted for %s page %d" % (kind, page))
            name = "%s_%05d.json.gz" % (kind, page)
            with open(os.path.join(out_dir, name), "wb") as f:
                f.write(gzip.compress(raw, mtime=0))
            files.append(name)
            token = json.loads(raw).get("next_page_token")
            page += 1
            if not token:
                break
    return seal_archive(out_dir, d, symbols, files, {"start": start, "end": end, "feed": "iex"})


def seal_archive(out_dir, d, symbols, files, request):
    digests = {n: hashlib.sha256(open(os.path.join(out_dir, n), "rb").read()).hexdigest() for n in sorted(files)}
    body = {"et_date": d.isoformat(), "symbols": list(symbols), "request": request, "files": digests,
            "assumptions": ASSUMPTIONS}
    seal = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode("ascii")).hexdigest()
    body["seal"] = seal
    with open(os.path.join(out_dir, "MANIFEST.json"), "w", encoding="ascii", newline="\n") as f:
        f.write(json.dumps(body, sort_keys=True, indent=1) + "\n")
    return seal


def verify_archive(out_dir):
    """Recompute every page digest and the seal; return the manifest or raise."""
    m = json.load(open(os.path.join(out_dir, "MANIFEST.json"), encoding="ascii"))
    on_disk = sorted(n for n in os.listdir(out_dir) if n.endswith(".json.gz"))
    if on_disk != sorted(m["files"]):
        raise ValueError("archive file set differs from manifest")
    for n, h in m["files"].items():
        if hashlib.sha256(open(os.path.join(out_dir, n), "rb").read()).hexdigest() != h:
            raise ValueError("digest mismatch: " + n)
    body = {k: m[k] for k in ("et_date", "symbols", "request", "files", "assumptions")}
    if hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode("ascii")).hexdigest() != m["seal"]:
        raise ValueError("seal mismatch")
    return m


# --- adapter ---------------------------------------------------------------------------------------

def load_records(out_dir):
    """Yield normalized records with original timestamp strings and integer nanoseconds."""
    m = verify_archive(out_dir)
    recs = []
    for n in sorted(m["files"]):
        kind = n.split("_")[0]
        body = json.loads(gzip.decompress(open(os.path.join(out_dir, n), "rb").read()))
        for sym, items in (body.get(kind) or {}).items():
            for it in items:
                recs.append({"kind": kind, "S": sym, "t_str": it["t"], "t_ns": rfc3339_ns(it["t"]), "raw": it})
    # chronological merge: time, quotes before trades at the same instant, symbol, then arrival in page order
    order = {"quotes": 0, "trades": 1}
    recs = [r for _, r in sorted(enumerate(recs), key=lambda x: (x[1]["t_ns"], order[x[1]["kind"]], x[1]["S"], x[0]))]
    return m, recs


class HistFixture:
    """Engine-compatible session built from a sealed archive."""
    synthetic = False
    retrospective = True

    def __init__(self, out_dir, spec_commit="2c78ac228d3744d728c034f9d7972a6550c1af39"):
        m, recs = load_records(out_dir)
        self.manifest = m
        self.n_records = len(recs)
        d = date.fromisoformat(m["et_date"])
        self.name = "HIST-IEX-" + m["et_date"]
        self.et_date = m["et_date"]
        self.session_start = at(9, 30)
        self.end = at(16, 2)
        self.archive_seal = m["seal"]
        self.header_seed = m["seal"]
        self.spec_commit = spec_commit
        self.c1_commit = "8c9f9db96b93e0f69638124e55f29fc23a8fe4b7"
        self.c2_commit = "2482b8e0aea5dfa9f8acebc42a733b24aae4b363"
        self.symbols = {s: {} for s in m["symbols"]}
        frames = []
        for r in recs:
            t = local_us(r["t_ns"], d)
            it = r["raw"]
            if r["kind"] == "quotes":
                msg = {"T": "q", "S": r["S"], "bp": float(it.get("bp", 0)), "ap": float(it.get("ap", 0)), "t": t}
            else:
                msg = {"T": "t", "S": r["S"], "i": it["i"], "p": float(it["p"]), "s": int(it["s"])}
            if frames and frames[-1][0] == t:
                frames[-1][1].append(msg)
            else:
                frames.append((t, [msg]))
        del recs                      # raw records are not retained; the sealed archive is the source
        self.frames = frames


def quote_cadence(rp, start=at(10, 5), end=at(15, 54, 30)):
    """Share of whole seconds in [start, end] with a fresh, valid quote, per symbol (the B1 question)."""
    out = {}
    for n, sym in sorted(rp.syms.items()):
        tot = ok = 0
        for t in range(start, end + 1, S):
            tot += 1
            ok += sym.quote(t) is not None
        out[n] = ok / tot if tot else None
    return out


def eligibility_share(rp, start=at(10, 5), end=at(15, 54, 30)):
    out = {}
    for n in sorted(rp.syms):
        ts = [t for t in range(start, end + 1, S) if (t, n) in rp.score_log]
        out[n] = (sum(1 for t in ts if rp.score_log[(t, n)]["eligible"]) / len(ts)) if ts else None
    return out
