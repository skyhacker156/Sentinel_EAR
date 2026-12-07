"""FD-RECON-1: standalone, GET-only RT04 reconciliation reader. Standard library only; imports no harness code.

  py -3.12 -I -B rt04_recon_read.py check RELEASE.json RELEASE_SHA256 CLOSURE.json     offline; uses nothing, writes nothing
  py -3.12 -I -B rt04_recon_read.py read  RELEASE.json RELEASE_SHA256 CLOSURE.json     ONE run per release

`read` sends at most eight GETs, in a fixed order, only to paper-api.alpaca.markets, with no retry, redirect or proxy:
account, positions, orders, FILL, CFEE, FEE, then positions and account again (to show the state was stable). The account
must match the registered FD-2 paper binding before anything else is read, and again on the last read.

Never touched: the RT04 journal and closure (hashed before and after). Written: the one-use release marker, a temporary authority lock,
and private responses under <home>/recon/<release sha256>/. The account response is never saved (FD-2: no persisted
account identifier); other responses are saved only after all reads, and any that carries an account identifier or credential, in any
JSON escaping, is withheld. Printed: numbers, dates and fixed words on the output contract only. Before anything is printed or RESULT.txt is
written, the whole output is checked against every identifier and credential seen; a match stops the run with nothing shown. The result is a NEW checkpoint: historical RT04 broker
deltas stay UNKNOWN. Nothing is attributed to a fee.

Exit: 0 complete; 3 complete with STOP flags; 1 refused, nothing sent and release unused; 2 stopped, release used.
"""
import hashlib
import hmac
import http.client
import json
import os
import re
import ssl
import sys
import time
import unicodedata
from datetime import datetime, timezone
from decimal import Decimal, localcontext

HOST = "paper-api.alpaca.markets"
ACCOUNT, POSITIONS = "/v2/account", "/v2/positions"
ORDERS = "/v2/orders?status=all&limit=500&direction=desc"
FILL, CFEE, FEE = (f"/v2/account/activities/{k}?direction=desc&page_size=100" for k in ("FILL", "CFEE", "FEE"))
SEQUENCE = (("account", ACCOUNT), ("positions", POSITIONS), ("orders", ORDERS), ("fill", FILL), ("cfee", CFEE),
            ("fee", FEE), ("positions_2", POSITIONS), ("account_2", ACCOUNT))
PATHS = frozenset(p for _, p in SEQUENCE)
LIMITS = {"orders": 500, "fill": 100, "cfee": 100, "fee": 100}
CLOSURE = "8453cfd96b132ea11dcaa47ccc7f8fdc917cf51d6359537ba02b83a446a77b39"
START_RELEASE = "76ef258077d8d7ac6f709d12d73b170f421fb0ff4cbb444df3ca5c15583885ed"
LEDGER_CASH, LEDGER_BTC = Decimal("2989.816430582"), Decimal("0.000220568")     # E1, RECONCILE seq 251
BTC_BOUND = Decimal("0.0025") * LEDGER_BTC                                       # adopted f_res x BTC credited
FEE_SINCE = "2026-12-06"
DOMAIN = b"sentinel-ear/v1/alpaca-paper-account-id\x00"                          # FD-2 (binding.py)
BTC = ("BTC/USD", "BTCUSD")
DONE = {"filled", "canceled", "expired", "rejected"}
DEC = re.compile(r"-?[0-9]{1,15}(\.[0-9]{1,18})?")
TS = re.compile(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:\.(\d{1,9}))?Z")
MAX_BYTES, TIMEOUT = 8 * 1024 * 1024, 15
RELEASE_FIELDS = {"gate": "FD-RECON-1", "scope": "RT04_GET_ONLY_RECONCILIATION_READ_ONCE", "host": HOST,
                  "rt04_closure_sha256": CLOSURE, "max_gets": "8"}


class Stop(Exception):
    pass


def need(ok, why):
    if not ok:
        raise Stop(why)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_file(path, what):
    try:
        with open(path, "rb") as f:
            return f.read()
    except OSError:
        raise Stop(f"{what} unreadable") from None


def unique(pairs):
    out = dict(pairs)
    need(len(out) == len(pairs), "duplicate JSON key")
    return out


def parse(data, what):
    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=unique)
    except (ValueError, RecursionError):
        raise Stop(f"{what} is not valid JSON") from None


def dec(v, what):
    need(isinstance(v, str) and DEC.fullmatch(v), f"{what} missing or not a decimal string")
    return Decimal(v)


# ---------------------------------------------------------------- privacy: typed projection, then a final identifier check
WORDS = {"status": ("ACTIVE", "INACTIVE", "filled", "canceled", "expired", "rejected", "new", "partially_filled", "executed", "correct"),
         "crypto_status": ("ACTIVE", "INACTIVE"), "currency": ("USD",), "symbol": ("BTC/USD", "BTCUSD", "USD", "BTC"),
         "shorting_enabled": (True, False), "trading_blocked": (True, False), "account_blocked": (True, False)}
NUMBERS = ("multiplier", "accrued_fees", "filled_qty", "filled_avg_price", "qty", "price", "net_amount")
FIELD_NAMES = ("activity_type", "account_id", "client_order_id", "created_at", "currency", "date", "description", "execution_id",
               "group_id", "id", "net_amount", "order_id", "per_share_amount", "price", "qty", "status", "symbol", "system_date")


def show(row, k):
    """The only way a venue field reaches the output: a fixed word, a decimal or a date, by field. Never free text."""
    v = row.get(k)
    if v is None:
        return "UNAVAILABLE"
    if k in WORDS:
        return next((str(w).lower() if w is True or w is False else w for w in WORDS[k] if type(w) is type(v) and w == v), "OTHER")
    if k in NUMBERS and isinstance(v, str) and DEC.fullmatch(v):
        return v
    if k == "date" and isinstance(v, str) and re.fullmatch(r"20[0-9]{2}-[0-9]{2}-[0-9]{2}", v):
        return v
    return "OTHER"


def canon(v):
    """Letters and digits only, caseless, after undoing (repeated) JSON \\uXXXX escapes and Unicode compatibility forms."""
    v, last = str(v), None
    while v != last:
        last, v = v, re.sub(r"\\+u([0-9a-fA-F]{4})", lambda m: chr(int(m[1], 16)), v)
    return "".join(c for c in unicodedata.normalize("NFKC", v).casefold() if c.isalnum())


def carries(v, private):
    c = canon(v)
    return any(p in c for p in private)


def account_ids(acct):
    out = {canon(acct[k]) for k in ("id", "account_number") if acct.get(k) is not None}
    need(all(len(x) >= 6 for x in out), "account identifier too short to protect")
    return out


def protect(values):
    """Canonical identifiers for the final output check. None, empty or whitespace means absent. One too short to check
    reliably, including one with no letters or digits at all, stops the run: never skipped."""
    out = {canon(v) for v in values if v is not None and str(v).strip()}
    need(all(len(c) >= 8 for c in out), "privacy check: identifier too short to protect; nothing shown")
    return out


def listing_ids(v):
    """Every identifier field at any depth: id, *_id, account_number, replaces, replaced_by."""
    if isinstance(v, list):
        return [i for x in v for i in listing_ids(x)]
    if not isinstance(v, dict):
        return []
    mine = [x for k, x in v.items() if (k == "id" or k.endswith("_id") or k in ("account_number", "replaces", "replaced_by"))]
    return [x for x in mine if not isinstance(x, (dict, list))] + [i for x in v.values() for i in listing_ids(x)]


def stamp(v, what):
    m = TS.fullmatch(v) if isinstance(v, str) else None
    need(m, f"{what} time missing or malformed")
    try:
        s = datetime.strptime(m[1], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
    except ValueError:
        raise Stop(f"{what} time missing or malformed") from None
    return int(s.timestamp()) * 10**9 + int((m[2] or "").ljust(9, "0"))


def default_home():
    if sys.platform.startswith("win"):
        need(os.environ.get("LOCALAPPDATA"), "LOCALAPPDATA is not set")
        return os.path.join(os.environ["LOCALAPPDATA"], "SentinelEAR")
    return os.path.join(os.path.expanduser("~"), ".local", "share", "sentinel_ear")


# ---------------------------------------------------------------- offline gates: before consumption, credentials or I/O
def check_release(path, typed, now_ns):
    need(re.fullmatch(r"[0-9a-f]{64}", typed or ""), "typed release SHA-256 malformed")
    data = read_file(path, "release record")
    need(sha(data) == typed, "release record does not match the typed SHA-256")
    rec = parse(data, "release record")
    need(isinstance(rec, dict) and set(rec) == set(RELEASE_FIELDS) | {"reader_sha256", "expires_utc"}
         and all(rec[k] == v for k, v in RELEASE_FIELDS.items()), "not an FD-RECON-1 single-read release")
    need(rec["reader_sha256"] == sha(read_file(os.path.abspath(__file__), "reader")), "release names a different reader")
    need(now_ns < stamp(rec["expires_utc"], "release expiry"), "release has expired")


def check_local(home, closure_path):
    raw = read_file(closure_path, "closure")
    need(sha(raw) == CLOSURE, "closure file is not the RT04 closure")
    reg = parse(read_file(os.path.join(home, "registry", "registry.json"), "private registry"), "private registry")
    key = read_file(os.path.join(home, "key", "binding.key"), "private binding key")
    paper = reg.get("paper") if isinstance(reg, dict) and reg.get("version") == 1 else None
    need(len(key) == 32 and isinstance(paper, dict) and isinstance(paper.get("root"), str)
         and re.fullmatch(r"[0-9a-f]{64}", str(paper.get("commitment"))), "no usable registered paper binding")
    jpath = os.path.join(paper["root"], "sl_pt_001i_state_paper", "journal.jsonl")
    jraw = read_file(jpath, "journal")
    J = [parse(x, "journal line") for x in jraw.split(b"\n") if x.strip()]
    prev = "0" * 64
    for i, r in enumerate(J):
        body = json.dumps({k: r[k] for k in ("seq", "prev", "type", "body")}, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=False).encode()
        need(r["seq"] == i and r["prev"] == prev and sha(body) == r["hash"], "journal chain broken")
        prev = r["hash"]
    d = parse(raw, "closure")["journal"]
    a, e = d["anchor_seq"], d["end_seq"]
    need(0 <= a < e == len(J) - 1 and J[a]["hash"] == d["anchor_hash"] and J[e]["hash"] == d["end_hash"]
         and J[a]["body"].get("release_sha256") == START_RELEASE, "journal does not end at the RT04 closure")
    R = J[a:]
    recs = [r["body"] for r in R if r["type"] == "RECONCILE"]
    need(recs and Decimal(recs[-1]["ledger"]["cash"]) == LEDGER_CASH and Decimal(recs[-1]["ledger"]["held_btc"]) == LEDGER_BTC,
         "ledger differs from E1")
    acks = [r["body"] for r in R if r["type"] == "ORDER_ACK"]
    fills = {str(r["body"]["fill_id"]): (Decimal(r["body"]["qty"]), Decimal(r["body"]["price"])) for r in R if r["type"] == "FILL"}
    need(len(acks) == 1 and fills, "RT04 does not hold exactly one acknowledged order with fills")
    return {"key": key, "commitment": paper["commitment"], "coid": acks[0]["coid"], "venue_id": str(acks[0]["venue_id"]),
            "fills": fills, "files": {jpath: sha(jraw), closure_path: sha(raw)}}


# ---------------------------------------------------------------- the only network code
def connection(host, timeout):
    return http.client.HTTPSConnection(host, 443, timeout=timeout, context=ssl.create_default_context())


def get(path, cred, connect):
    need(path in PATHS, "path not on the fixed list")
    conn = connect(HOST, TIMEOUT)
    try:
        conn.request("GET", path, headers=dict(cred, Accept="application/json"))
        r = conn.getresponse()
        raw = r.read(MAX_BYTES + 1)
        status, length = r.status, r.getheader("Content-Length")
    except (OSError, http.client.HTTPException) as e:
        raise Stop(f"read failed: {type(e).__name__}") from None
    finally:
        conn.close()
    need(status == 200, f"read failed: HTTP {int(status)}")
    need(len(raw) <= MAX_BYTES and (length is None or length == str(len(raw))), "read incomplete")
    return raw


def bound(acct, loc):
    i = acct.get("id") if isinstance(acct, dict) else None
    need(isinstance(i, str) and i.strip(), "account identifier unavailable")
    c = hmac.new(loc["key"], DOMAIN + i.strip().encode(), hashlib.sha256).hexdigest()
    need(hmac.compare_digest(c, loc["commitment"]), "account is not the registered paper account")


def collect(loc, cred, connect, folder, clock):
    docs, times, raws, sums = {}, {}, {}, []
    private = {canon(v) for v in cred.values()}
    for name, path in SEQUENCE:
        raw = get(path, cred, connect)
        times[name] = clock()
        docs[name] = d = parse(raw, name)
        if path == ACCOUNT:
            bound(d, loc)                                             # before any other read
            private |= account_ids(d)
            continue
        need(isinstance(d, list) and all(isinstance(x, dict) for x in d), f"{name} is not a list of records")
        need(len(d) < LIMITS.get(name, 10**9), f"{name} listing may be truncated")
        raws[name] = raw
    for name, raw in raws.items():                                    # only now: every identifier is known
        if carries(raw.decode("utf-8"), private):
            sums.append(f"withheld (carries an account identifier or credential)  {name}")
            continue
        with open(os.path.join(folder, name + ".json"), "xb") as f:
            f.write(raw)
        sums.append(f"{sha(raw)}  {name}.json")
    with open(os.path.join(folder, "SHA256SUMS"), "x", encoding="ascii") as f:
        f.write("\n".join(sums) + "\n")
    for name in raws:
        private |= protect(listing_ids(docs[name]))
    private |= protect((loc["coid"], loc["venue_id"], *loc["fills"]))
    return docs, times, private


# ---------------------------------------------------------------- pure evaluation
def holding(rows):
    mine = [x for x in rows if x.get("symbol") in BTC]
    need(len(mine) <= 1, "more than one BTC position row")
    if not mine:
        return Decimal(0), Decimal(0), len(rows)
    x = mine[0]
    need(x.get("asset_class", "crypto") == "crypto", "BTC position is not crypto")
    need(x.get("side", "long") == "long", "BTC position is not long")
    avail = dec(x["qty_available"], "available BTC") if x.get("qty_available") is not None else None
    return dec(x.get("qty"), "BTC quantity"), avail, len(rows) - 1


def evaluate(docs, loc):
    flags, out = [], []
    with localcontext() as c:
        c.prec = 60
        acct = docs["account"]
        cash, (btc, avail, other) = dec(acct.get("cash"), "cash"), holding(docs["positions"])
        cash2, (btc2, avail2, other2) = dec(docs["account_2"].get("cash"), "cash"), holding(docs["positions_2"])
        stable = (cash, btc, avail, other) == (cash2, btc2, avail2, other2)
        if not stable:
            flags.append("broker state changed during the read")
        out.append(("broker_cash", f"{cash:f} then {cash2:f}"))
        out.append(("broker_btc", f"{btc:f} then {btc2:f}"))
        out.append(("broker_btc_available", " then ".join("UNAVAILABLE" if v is None else f"{v:f}" for v in (avail, avail2))))
        out.append(("stable", "yes" if stable else "no"))
        out.append(("other_positions", str(other2)))
        for k in ("status", "crypto_status", "currency", "multiplier", "shorting_enabled", "trading_blocked", "account_blocked",
                  "accrued_fees"):
            out.append(("account." + k, show(acct, k)))
        if avail2 is not None and avail2 != btc2:
            flags.append("available BTC differs from held BTC")
        if other2:
            flags.append("other positions held")
        orders = docs["orders"]
        mine = [o for o in orders if o.get("client_order_id") == loc["coid"] or o.get("id") == loc["venue_id"]]
        if len(mine) != 1 or mine[0].get("id") != loc["venue_id"] or mine[0].get("client_order_id") != loc["coid"]:
            flags.append("RT04 BUY not found exactly once")
            later = None
        else:
            o = mine[0]
            ok = (o.get("symbol") in BTC and o.get("side") == "buy" and o.get("status") == "filled"
                  and dec(o.get("filled_qty"), "filled quantity") == LEDGER_BTC)
            if not ok:
                flags.append("RT04 BUY differs from the journal")
            out.append(("rt04_buy", " ".join(f"{k} {show(o, k)}" for k in ("status", "filled_qty", "filled_avg_price"))))
            t0 = stamp(o.get("submitted_at"), "RT04 order")
            later = sum(stamp(x.get("submitted_at"), "order") >= t0 for x in orders) - 1
            if later:
                flags.append("other orders submitted at or after RT04")
        opened = sum(x.get("status") not in DONE for x in orders)
        if opened:
            flags.append("orders not terminal")
        out.append(("orders", f"total {len(orders)} not_terminal {opened} other_at_or_after_rt04 {'UNKNOWN' if later is None else later}"))
        mf = [x for x in docs["fill"] if x.get("order_id") == loc["venue_id"]]
        got = {str(x.get("id")): (dec(x.get("qty"), "fill quantity"), dec(x.get("price"), "fill price")) for x in mf}
        same = got == loc["fills"] and len(got) == len(mf)
        if not same:
            flags.append("RT04 fills differ from the journal")
        out.append(("rt04_fills", f"{len(mf)} match_journal {'yes' if same else 'no'}"))
        if mf:
            t1 = min(stamp(x.get("transaction_time"), "fill") for x in mf)
            n = sum(stamp(x.get("transaction_time"), "fill") >= t1 for x in docs["fill"]) - len(mf)
            out.append(("other_fills_at_or_after_rt04", str(n)))
            if n:
                flags.append("other fills at or after RT04")
        for kind in ("cfee", "fee"):
            rows = docs[kind]
            new = [x for x in rows if show(x, "date")[:1] != "2" or x["date"] >= FEE_SINCE]     # undated rows are shown
            out.append((kind + "_rows", f"since_{FEE_SINCE} {len(new)} earlier {len(rows) - len(new)}"))
            for x in new:
                out.append((kind, " ".join(f"{k}={show(x, k)}" for k in ("date", "symbol", "qty", "price", "net_amount", "status"))
                            + f" links_rt04_order={'yes' if x.get('order_id') == loc['venue_id'] else 'no'}"
                            + " fields=" + ",".join(k for k in FIELD_NAMES if k in x)
                            + f" unlisted_fields={sum(k not in FIELD_NAMES for k in x)}"))
        dc, db = LEDGER_CASH - cash2, LEDGER_BTC - btc2
        out.append(("ledger_seq251", f"cash {LEDGER_CASH} btc {LEDGER_BTC:f}"))
        out.append(("delta_cash_ledger_minus_broker", f"{dc:+f}"))
        out.append(("delta_btc_ledger_minus_broker", f"{db:+f}"))
        out.append(("cash_delta_under_one_cent", "yes" if abs(dc) < Decimal("0.01") else "no"))
        out.append(("btc_delta_within_f_res", f"{'yes' if 0 <= db <= BTC_BOUND else 'no'} (0 to {BTC_BOUND.normalize():f})"))
        cap = 0 < btc2 <= LEDGER_BTC
        out.append(("broker_btc_within_bought", "yes" if cap else "no"))
        if not cap:
            flags.append("broker BTC is zero, negative or more than RT04 bought")
    return out, flags


# ---------------------------------------------------------------- command
def run(argv, *, home=None, connect=connection, env=os.environ, clock=time.time_ns, write=print):
    if len(argv) != 4 or argv[0] not in ("check", "read"):
        write("usage: check|read RELEASE.json RELEASE_SHA256 CLOSURE.json")
        return 1
    mode, rel, typed, closure = argv
    lock, used = None, False
    try:
        home = home or default_home()
        check_release(rel, typed, clock())
        loc = check_local(home, closure)
        marker = os.path.join(home, "releases", typed + ".consumed")
        folder, lock_path = os.path.join(home, "recon", typed), os.path.join(home, "authority.lock")
        need(not os.path.exists(marker) and not os.path.exists(folder), "this release was already used")
        need(not os.path.exists(lock_path), "another Sentinel invocation holds authority.lock")
        if mode == "check":
            write("CHECK PASS: release, reader, RT04 closure, journal and binding files OK; nothing sent, release unused")
            return 0
        k, s = env.get("APCA_API_KEY_ID"), env.get("APCA_API_SECRET_KEY")
        need(k and s, "paper credentials not set in this shell")
        need(all(re.fullmatch(r"[\x21-\x7e]+", v) for v in (k, s)), "paper credentials malformed")
        os.close(os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
        lock = lock_path
        os.makedirs(os.path.dirname(marker), exist_ok=True)
        with open(marker, "x", encoding="ascii") as f:
            f.write("consumed\n")
        used = True
        os.makedirs(folder, mode=0o700)
        docs, times, private = collect(loc, {"APCA-API-KEY-ID": k, "APCA-API-SECRET-KEY": s}, connect, folder, clock)
        out, flags = evaluate(docs, loc)
        need(all(sha(read_file(p, "evidence")) == h for p, h in loc["files"].items()), "RT04 evidence changed during the read")
        utc = [datetime.fromtimestamp(times[n] // 10**9, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") for n in ("account", "account_2")]
        lines = ["RT04 RECONCILIATION READ (FD-RECON-1): NEW CHECKPOINT; historical RT04 broker deltas remain UNKNOWN; no fee attributed",
                 f"checkpoint {utc[0]} to {utc[1]}"] + [f"{a}: {b}" for a, b in out] + ["evidence_unchanged: yes"]
        lines += ["STOP FLAG: " + x for x in flags] + ["RECON READ COMPLETE" + (" WITH STOP FLAGS" if flags else "")]
        need(not any(carries(x, private) for x in lines) and not carries("\n".join(lines), private),
             "privacy check: output matches an identifier or credential; nothing shown")
        with open(os.path.join(folder, "RESULT.txt"), "x", encoding="ascii") as f:
            f.write("\n".join(lines) + "\n")
        for x in lines:
            write(x)
        return 3 if flags else 0
    except Stop as e:
        why = str(e)
    except Exception as e:                                            # never a traceback: it could carry private values
        why = "unexpected " + type(e).__name__
    finally:
        if lock:
            os.remove(lock)
    write(f"STOP: {why} -- " + ("release USED; do not rerun" if used else "nothing sent; release unused"))
    return 2 if used else 1


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
