"""Builds the OFFLINE pre-flight / scan fixture (Alpaca-shaped bodies, synthetic values). No network.

    python -B tests_i/preflight_fixture.py        -> writes tests_i/fixtures/preflight_offline.json
Shapes follow Alpaca docs (account, asset, positions, orders, activities, v1beta3 crypto bars / latest quotes);
values are SYNTHETIC. Account identifiers are fake.
"""
import datetime as dt, json, os, sys
from urllib.parse import quote as urlq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.dont_write_bytecode = True
from helpers import synth_bars, NS                                # noqa: E402
from sl_pt_001i import acquisition as AQ                          # noqa: E402

P, D = "paper-api.alpaca.markets", "data.alpaca.markets"
DATA = "/v1beta3/crypto/us"
NOW = 1_796_000_000 * NS + 300 * 60 * NS + 20 * NS                # 20 s past a minute boundary
PROBE = "SL1I-PREFLIGHT-0000000000000000"


def iso(ns):
    return dt.datetime.fromtimestamp(ns // NS, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def target(url):
    return url.split("://", 1)[1]


def ok(body):
    return {"status": 200, "json": body}


def universe():
    A = lambda s, **k: dict({"symbol": s, "class": "crypto", "status": "active", "tradable": True, "exchange": "CRXL",
                             "min_order_size": "0.0001", "min_trade_increment": "0.0001", "price_increment": "0.01",
                             "fractionable": True}, **k)
    assets = [A("BTC/USD"), A("ETH/USD"), A("SOL/USD"), A("DOGE/USD"), A("LINK/USD"), A("AVAX/USD"), A("UNI/USD"),
              A("OLD/USD", status="inactive"), A("ETH/BTC"), A("USDT/USD")]
    px = {"BTC/USD": 90000, "ETH/USD": 3000, "SOL/USD": 150, "DOGE/USD": 0.2, "LINK/USD": 15, "AVAX/USD": 30,
          "UNI/USD": 8, "USDT/USD": 1.0}
    drift = {"SOL/USD": 0.0006, "ETH/USD": 0.0002, "DOGE/USD": -0.0004, "AVAX/USD": 0.0005}
    return assets, px, drift


def build(now=NOW, minutes=300, batch=50, scenario="ok"):
    fx = {}
    end = now // (60 * NS) * 60 * NS
    acct = {"id": "00000000-fake-fake-fake-000000000000", "account_number": "PAFAKE000", "status": "ACTIVE",
            "crypto_status": "ACTIVE", "currency": "USD", "cash": "500", "equity": "500", "buying_power": "500",
            "non_marginable_buying_power": "500", "multiplier": "1", "trading_blocked": False, "account_blocked": False,
            "transfers_blocked": False, "shorting_enabled": False, "pattern_day_trader": False, "crypto_tier": 1}
    assets, px, drift = universe()
    fx[P + "/v2/account"] = ok(acct)
    fx[P + "/v2/assets/" + urlq("BTC/USD", safe="")] = ok(assets[0])
    fx[P + "/v2/positions"] = ok([])
    fx[P + "/v2/orders?status=open&limit=500"] = ok([])
    fx[P + "/v2/orders?status=open"] = ok([])                          # engine's open-order read
    fx[P + "/v2/orders?status=all&limit=500&direction=desc"] = ok([])
    fx[P + "/v2/orders:by_client_order_id?client_order_id=" + urlq(PROBE, safe="")] = {"status": 404, "json": {"code": 40410000, "message": "order not found"}}
    fx[P + "/v2/account/activities/FILL?page_size=100"] = ok([])
    fx[P + "/v2/assets?asset_class=crypto"] = ok(assets)

    last = {}

    def bars_for(s, start, stop, p0=None):
        n = (stop - start) // (60 * NS)
        b = synth_bars(n, start, p0 or px[s], drift=drift.get(s, 0.0), vol=0.0002 if s == "USDT/USD" else 0.0015,
                       seed=sum(map(ord, s)))
        return [{"t": iso(t), "o": o, "h": h, "l": l, "c": c, "v": v, "n": 10, "vw": c} for (t, o, h, l, c, v) in b]

    def quote(s, last):
        sp = last * 0.0002
        return {"bp": round(last - sp / 2, 6), "ap": round(last + sp / 2, 6), "bs": 1e6 / last, "as": 1e6 / last,
                "t": iso(now - 2 * NS)}

    # check-mode BTC quote and 15-min bars
    b15 = bars_for("BTC/USD", end - 15 * 60 * NS, end)
    fx[D + DATA + "/latest/quotes?symbols=" + urlq("BTC/USD", safe="")] = ok({"quotes": {"BTC/USD": quote("BTC/USD", b15[-1]["c"])}})
    u = AQ.plan(["BTC/USD"], end - 15 * 60 * NS, end, batch=1)[0]["url"]
    fx[target(u)] = ok({"bars": {"BTC/USD": b15}, "next_page_token": None})
    # smoke test / live-market decision bar: the last 10 minutes
    u = AQ.plan(["BTC/USD"], end - 10 * 60 * NS, end, batch=1)[0]["url"]
    fx[target(u)] = ok({"bars": {"BTC/USD": b15[-10:]}, "next_page_token": None})
    # scan-mode batches
    elig = sorted(a["symbol"] for a in assets if a["status"] == "active" and a["symbol"].endswith("/USD"))
    start = end - minutes * 60 * NS
    for i in range(0, len(elig), batch):
        chunk = elig[i:i + batch]
        req = AQ.plan(chunk, start, end, batch=len(chunk))
        bars = {s: bars_for(s, start, end) for s in chunk}
        last.update({s: bars[s][-1]["c"] for s in chunk})
        # two pages: split by symbol halves, explicit null token on the last
        half = len(chunk) // 2
        p1 = {"bars": {s: bars[s] for s in chunk[:half]}, "next_page_token": "PAGE2"}
        p2 = {"bars": {s: bars[s] for s in chunk[half:]}, "next_page_token": None}
        if scenario == "token_missing":
            p2.pop("next_page_token")
        fx[target(req[0]["url"])] = ok(p1)
        fx[target(req[0]["url"]) + "&page_token=PAGE2"] = ok(p2)
        fx[target(req[1]["url"])] = ok({"quotes": {s: quote(s, bars[s][-1]["c"]) for s in chunk}})
    # outcome follow-up, fetched 38 min after the scan (decision deadline + 5 min + 30 min + margin):
    # bars [floor(now), floor(now) + 37 min)
    o_start = end; o_end = end + 37 * 60 * NS
    for i in range(0, len(elig), batch):
        chunk = elig[i:i + batch]
        u = AQ.plan(chunk, o_start, o_end, batch=len(chunk))[0]["url"]
        fx[target(u)] = ok({"bars": {s: bars_for(s, o_start, o_end, last[s]) for s in chunk}, "next_page_token": None})
    return {"now_ns": str(now), "outcomes_now_ns": str(now + 38 * 60 * NS), "smoke_now_ns": str(now), "probe_coid": PROBE, "note": "SYNTHETIC offline fixture; Alpaca-shaped bodies", "fixtures": fx}


if __name__ == "__main__":
    out = os.path.join(HERE, "fixtures", "preflight_offline.json")
    with open(out, "w", newline="\n") as f:
        json.dump(build(), f, indent=1, sort_keys=True)
    print(out)
