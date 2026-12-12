"""Strike I-4 §3: live selected USD pair market data for the engine, through the corrected V1/V2 and the frozen Q1-Q5.

Read-only (keyless data host, transport.ReadOnlyTransport). Each call is a FRESH request; nothing is cached, so
the engine's pre-send gate always sees a new quote and a new decision bar.
- quote(): latest quote. The frozen check_quote_response (V1 for the quote: identity encoding, exactly the requested pair) and
  validate_quote (Q1-Q5) must all PASS; otherwise MarketDataInvalid. Values are exact (frozen quote_values).
- bar_t(): the decision bar = the latest 1-minute bar COMPLETED by now (t + 60 s <= now), from a bars response
  that passes V1 and the corrected, independent V2 (v1v2.check_bars_response); otherwise MarketDataInvalid.
The engine turns MarketDataInvalid into a kill of the authorization (no order), never into a default value.
"""
import time

from sl_pt_001.validate import build_header_artifact, check_quote_response, validate_quote, quote_values
from sl_pt_001.exact import parse_rfc3339_ns

from .paper_pair import endpoint
from .v1v2 import check_bars_response
from .lifecycle import Quote, NS
from . import acquisition as AQ

DATA = "https://data.alpaca.markets/v1beta3/crypto/us"
SYMBOL = "BTC/USD"


class MarketDataInvalid(ValueError):
    pass


def _artifact(r):
    return build_header_artifact("1.1", r.status, r.reason or "", r.header_fields)


class LiveMarket:
    def __init__(self, transport, clock=time.time_ns, sleeper=time.sleep, *, symbol=SYMBOL):
        endpoint(symbol)
        self.symbol = symbol
        self.t, self.clock, self._sleep = transport, clock, sleeper
        self.log = []

    def quote(self):
        r = self.t.get(DATA + "/latest/quotes?symbols=" + self.symbol.replace("/", "%2F"))
        if r.raw is None:
            self.log.append({"kind": "quote", "class": r.cls}); raise MarketDataInvalid(f"quote response {r.cls}")
        qr = check_quote_response(_artifact(r), r.raw, symbol=self.symbol)
        q = validate_quote(qr["quote"])
        self.log.append({"kind": "quote", "class": r.cls, "V1_quote": qr["V1_quote"], **q})
        if qr["V1_quote"] != "PASS" or any(v != "PASS" for v in q.values()):
            raise MarketDataInvalid(f"quote V1 {qr['V1_quote']} Q1-Q5 {q}")
        v = quote_values(qr["quote"])
        return Quote(v["bid"], v["ask"], v["t"], self.symbol)

    def bar_t(self):
        now = self.clock()
        end = now // (60 * NS) * 60 * NS; start = end - 10 * 60 * NS
        url = AQ.plan([self.symbol], start, end, batch=1)[0]["url"]
        r = self.t.get(url)
        if r.raw is None:
            self.log.append({"kind": "bars", "class": r.cls}); raise MarketDataInvalid(f"bars response {r.cls}")
        out = check_bars_response(_artifact(r), r.raw, symbol=self.symbol)
        self.log.append({"kind": "bars", "class": r.cls, "V1": out["V1"], "V2": out["V2"],
                         "V2_corrected": out.get("V2_corrected", "no"), "subreason": out.get("subreason")})
        if out["V1"] != "PASS" or out["V2"] != "PASS":
            raise MarketDataInvalid(f"bars V1 {out['V1']} V2 {out['V2']} ({out.get('subreason')})")
        done = []
        for b in out["bars"]:
            try:
                t = parse_rfc3339_ns(str(b["t"]))
            except Exception:
                raise MarketDataInvalid("bar timestamp unparseable") from None
            if t + 60 * NS <= now:
                done.append(t)
        if not done:
            raise MarketDataInvalid("no completed selected bar in the last 10 minutes")
        return max(done)

    def sleep(self, s):
        self._sleep(s)
