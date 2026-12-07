"""Offline fake of the Alpaca PAPER trading API at the HTTP level (for order_transport tests). Response SHAPES follow
Alpaca docs [OBS docs; UNV on paper]; values are synthetic. No socket is ever opened.

Behaviour: IOC limit orders fill fully at the limit when marketable at the configured touch, else cancel with 0
filled. Positions report symbol BTCUSD / asset_class crypto. FILL activities carry order_id (not client_order_id).
Knobs: fill_lag (first n activity reads omit the newest fill), over_report (order filled_qty doubled),
submit_fault ('connect' | 'send' | 'lost' | 'garbled' | None), history (pre-existing unrelated orders).
"""
import json
from fractions import Fraction
from urllib.parse import urlsplit, parse_qs


class FakeAlpaca:
    def __init__(self, cash="500", bid="90000.10", ask="90010.55", fill_lag=0, over_report=False, submit_fault=None,
                 account_id="fake"):
        self.account_id = account_id
        self.cash, self.btc = Fraction(cash), Fraction(0)
        self.bid, self.ask = Fraction(bid), Fraction(ask)
        self.orders, self.fills, self.requests = [], [], []
        self.fill_lag, self.over_report, self.submit_fault = fill_lag, over_report, submit_fault
        self.history = []

    def factory(self, host, timeout):
        return _Conn(self, host)

    def handle(self, method, target, body):
        u = urlsplit(target); q = {k: v[0] for k, v in parse_qs(u.query).items()}
        p = u.path
        if method == "POST" and p == "/v2/orders":
            return self._submit(json.loads(body))
        if method == "GET" and p == "/v2/orders:by_client_order_id":
            for o in self.orders:
                if o["client_order_id"] == q.get("client_order_id"):
                    return 200, self._view(o)
            return 404, {"code": 40410000, "message": "order not found"}
        if method == "GET" and p == "/v2/orders":
            rows = self.history + [self._view(o) for o in self.orders]
            if q.get("status") == "open":
                rows = [o for o in rows if o["status"] in ("new", "accepted", "partially_filled")]
            return 200, rows[-int(q.get("limit", 50)):]
        if method == "GET" and p == "/v2/account":
            return 200, {"id": self.account_id, "account_number": "PAFAKE", "status": "ACTIVE", "crypto_status": "ACTIVE",
                         "currency": "USD", "cash": str(self._dec(self.cash)), "equity": str(self._dec(self.cash + self.btc * self.bid)),
                         "multiplier": "1", "trading_blocked": False, "account_blocked": False, "shorting_enabled": False}
        if method == "GET" and p == "/v2/positions":
            return 200, ([{"symbol": "BTCUSD", "asset_class": "crypto", "exchange": "CRXL", "qty": str(self._dec(self.btc)),
                           "side": "long", "asset_id": "fake-btc", "qty_available": str(self._dec(self.btc))}] if self.btc else [])
        if method == "GET" and p == "/v2/account/activities/FILL":
            visible = self.fills[:-1] if self.fill_lag > 0 and self.fills else list(self.fills)
            if self.fill_lag > 0 and self.fills:
                self.fill_lag -= 1
            return 200, list(reversed(visible))
        return 404, {"message": "not found"}

    @staticmethod
    def _dec(x):
        from sl_pt_001.exact import to_decimal_string
        return to_decimal_string(Fraction(x))

    def _view(self, o):
        v = dict(o)
        if self.over_report and Fraction(o["filled_qty"]) > 0:
            v["filled_qty"] = str(self._dec(Fraction(o["filled_qty"]) * 2))
        return v

    def _submit(self, b):
        if any(o["client_order_id"] == b["client_order_id"] for o in self.orders):
            return 422, {"code": 40010001, "message": "client_order_id must be unique"}
        if b.get("time_in_force") != "ioc" or b.get("type") != "limit" or b.get("symbol") != "BTC/USD":
            return 422, {"code": 42210000, "message": "unsupported order"}
        q, L = Fraction(b["qty"]), Fraction(b["limit_price"])
        oid = f"ord-{len(self.orders) + 1:04d}"
        o = {"id": oid, "client_order_id": b["client_order_id"], "symbol": "BTC/USD", "asset_class": "crypto",
             "side": b["side"], "type": "limit", "time_in_force": "ioc", "qty": b["qty"], "limit_price": b["limit_price"],
             "filled_qty": "0", "filled_avg_price": None, "status": "canceled", "created_at": "2026-11-28T23:00:00Z"}
        marketable = (b["side"] == "buy" and L >= self.ask) or (b["side"] == "sell" and L <= self.bid)
        if b["side"] == "sell" and q > self.btc:
            return 403, {"code": 40310000, "message": "insufficient balance for BTC"}
        if b["side"] == "buy" and q * L > self.cash:
            return 403, {"code": 40310000, "message": "insufficient balance for USD"}
        if marketable:
            if b["side"] == "buy":
                self.cash -= q * L; self.btc += q
            else:
                self.cash += q * L; self.btc -= q
            o.update(filled_qty=b["qty"], filled_avg_price=b["limit_price"], status="filled")
            self.fills.append({"id": f"20261128230000000::fill-{len(self.fills) + 1}", "activity_type": "FILL",
                               "transaction_time": "2026-11-28T23:00:00.123Z", "type": "fill", "price": b["limit_price"],
                               "qty": b["qty"], "side": b["side"], "symbol": "BTC/USD", "leaves_qty": "0",
                               "order_id": oid, "cum_qty": b["qty"], "order_status": "filled"})
        self.orders.append(o)
        return 200, o


class _Conn:
    def __init__(self, venue, host):
        self.v, self.host = venue, host

    def connect(self):
        if self.v.submit_fault == "connect":
            raise ConnectionRefusedError("refused")

    def request(self, method, target, body=None, headers=None):
        self.v.requests.append({"method": method, "target": target, "headers": dict(headers or {}), "body": body})
        if method == "POST" and self.v.submit_fault == "lost":
            raise TimeoutError("read timed out")                       # never reached the venue: truly lost
        if method == "POST" and self.v.submit_fault == "send":
            self.v.handle(method, target, body)                        # the venue accepted it ...
            raise TimeoutError("read timed out")                       # ... the client never saw the answer
        self._resp = self.v.handle(method, target, body)

    def getresponse(self):
        st, obj = self._resp
        raw = json.dumps(obj).encode()
        if self.v.submit_fault == "garbled" and self.v.requests[-1]["method"] == "POST":
            raw = b"<html>502 bad gateway</html>"
        return _Resp(st, raw)

    def close(self):
        pass


class _Resp:
    reason = "OK"

    def __init__(self, status, raw):
        self.status, self._raw = status, raw

    def read(self, n=-1):
        return self._raw

    def getheader(self, name, default=None):
        return str(len(self._raw)) if name.lower() == "content-length" else default

    def getheaders(self):
        return [("Content-Type", "application/json"), ("Content-Length", str(len(self._raw)))]
