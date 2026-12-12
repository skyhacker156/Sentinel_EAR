"""Paper-only broker interface: endpoint enforcement, request construction, and an offline stub venue.

ENFORCEMENT (structural): every request passes guard() BEFORE any transport is called. Only HTTPS to exactly
paper-api.alpaca.markets on allowlisted paths and methods is admitted; the live host api.alpaca.markets and every
other host are refused. The default transport refuses all I/O: live connectivity is not authorised (Strike I-1).

Alpaca facts used [OBS, docs.alpaca.markets, read 2026-11-28]: crypto supports market/limit/stop_limit and
time_in_force gtc/ioc; symbols are 'BTC/USD'. [UNV]: exact IOC partial-fill terminal status on paper; fee posting on
paper (docs say fees post end of day). Credentials are never stored here: the caller supplies headers at send time,
and redact() removes them from anything recorded.
"""
from fractions import Fraction
from urllib.parse import urlsplit
import json

PAPER_HOST = "paper-api.alpaca.markets"
LIVE_HOST = "api.alpaca.markets"
ALLOWED = {
    ("POST", "/v2/orders"), ("GET", "/v2/orders"), ("DELETE", "/v2/orders"),
    ("GET", "/v2/orders:by_client_order_id"), ("GET", "/v2/account"), ("GET", "/v2/positions"),
    ("GET", "/v2/assets"), ("GET", "/v2/account/activities"),
}
SECRET_HEADERS = {"apca-api-key-id", "apca-api-secret-key", "authorization"}
TERMINAL = {"filled", "canceled", "expired", "rejected"}


class EndpointRefused(PermissionError):
    pass


class NotAuthorized(PermissionError):
    pass


class BrokerReadError(IOError):
    """A broker READ (account, positions, orders, fills) did not return a complete, well-formed answer. Reads never
    change venue state; the caller treats the state as unknown (refuse / kill), never as empty."""


class TransportUncertain(IOError):
    """The request may or may not have reached the venue (timeout / connection reset after send began)."""


class TransportNotSent(IOError):
    """Definitively not sent: failure before any request byte left the process (DNS, connection refused, TLS)."""


# I2-G06: only RECOGNISED venue rejections are definitive. Alpaca error bodies carry a numeric "code" and a "message".
# Codes below are DOCUMENTED Alpaca codes [UNV on paper; cannot be exercised by a GET-only pre-flight]:
#   40310000 forbidden (e.g. insufficient balance / buying power), 42210000 unprocessable (invalid order parameters).
RECOGNISED_REJECTIONS = {(403, 40310000), (422, 42210000)}


def classify_submit(resp):
    """I1-G07 / I2-G06. ACCEPTED: HTTP 200 with an order id and status. REJECTED (definitive, the order does not
    exist): a RECOGNISED (http, code) pair whose message is not about client_order_id. Everything else, including
    unrecognised 4xx, a duplicate client_order_id (an order with this COID exists), 429, 5xx and malformed or
    unparseable bodies, is UNCERTAIN (AMBIGUOUS)."""
    if not isinstance(resp, dict) or "_http" not in resp:
        return "UNCERTAIN"
    h = resp["_http"]
    if h == 200 and resp.get("id") and resp.get("status"):
        return "ACCEPTED"
    msg, code = resp.get("message"), resp.get("code")
    if isinstance(msg, str) and "client_order_id" in msg:
        return "UNCERTAIN"
    if isinstance(code, int) and not isinstance(code, bool) and (h, code) in RECOGNISED_REJECTIONS and isinstance(msg, str):
        return "REJECTED"
    return "UNCERTAIN"


BTC_POSITION_SYMBOLS = {"BTCUSD", "BTC/USD"}


def btc_position(positions, symbol="BTC/USD"):
    """One exact crypto pair. BTC/USD by default. Other instruments are never aggregated."""
    qty, n, foreign = Fraction(0), 0, []
    for x in positions or []:
        sym = x.get("symbol")
        if sym in (symbol, symbol.replace("/", "")):
            if x.get("asset_class", "crypto") != "crypto":
                raise ValueError(f"{symbol} position with asset_class {x.get('asset_class')!r}")
            n += 1; qty = Fraction(x["qty"])
        else:
            foreign.append(sym)
    if n > 1:
        raise ValueError(f"more than one {symbol} position row")
    return qty, sorted(foreign)


def _path_key(method, path):
    if path.startswith("/v2/orders:by_client_order_id"):
        return (method, "/v2/orders:by_client_order_id")
    for m, p in ALLOWED:
        if m == method and (path == p or path.startswith(p + "/")):
            return (m, p)
    return None


def guard(method, url):
    u = urlsplit(url)
    if u.scheme != "https":
        raise EndpointRefused(f"scheme {u.scheme!r} refused")
    if u.hostname == LIVE_HOST:
        raise EndpointRefused("LIVE host refused: paper only")
    if u.hostname != PAPER_HOST or u.port not in (None, 443) or u.username or u.password:
        raise EndpointRefused(f"host {u.hostname!r} refused")
    if _path_key(method, u.path) is None:
        raise EndpointRefused(f"{method} {u.path} not allowlisted")
    return True


def redact(headers):
    return {k: ("<redacted>" if k.lower() in SECRET_HEADERS else v) for k, v in headers.items()}


def refuse_transport(method, url, headers, body, **kw):
    raise NotAuthorized("authenticated broker connectivity is not authorised (Strike I-1: offline only)")


class AlpacaPaperClient:
    """Builds Alpaca paper requests and sends them through an injected transport (default: refuse)."""

    def __init__(self, transport=refuse_transport, auth_headers=None):
        self.transport = transport
        self._auth = auth_headers or {}

    def _call(self, method, path, body=None, send_gate=None):
        url = "https://" + PAPER_HOST + path
        guard(method, url)                                   # before any I/O
        headers = dict(self._auth, **{"Accept": "application/json", "Content-Type": "application/json"})
        payload = None if body is None else json.dumps(body, separators=(",", ":"), sort_keys=True).encode()
        if send_gate is not None:                            # EAR-0024 (CX-01): checked after connect, before bytes
            return self.transport(method, url, headers, payload, send_gate=send_gate)
        return self.transport(method, url, headers, payload)

    @staticmethod
    def order_body(coid, side, qty, limit_price, symbol="BTC/USD", tif="ioc"):
        if side not in ("buy", "sell"):
            raise ValueError("side must be buy or sell")
        return {"symbol": symbol, "qty": str(qty), "side": side, "type": "limit", "time_in_force": tif,
                "limit_price": str(limit_price), "client_order_id": coid}

    def submit_order(self, body, send_gate=None):
        return self._call("POST", "/v2/orders", body, send_gate=send_gate)

    def get_order_by_coid(self, coid):
        return self._call("GET", "/v2/orders:by_client_order_id?client_order_id=" + coid)

    def list_open_orders(self):
        return self._call("GET", "/v2/orders?status=open")

    LISTING_LIMIT = 500

    def list_all_orders(self, after_iso=None, limit=LISTING_LIMIT):
        q = f"/v2/orders?status=all&limit={limit}&direction=desc" + (f"&after={after_iso}" if after_iso else "")
        return self._call("GET", q)

    def get_account(self):
        return self._call("GET", "/v2/account")

    def get_positions(self):
        return self._call("GET", "/v2/positions")

    def get_fills(self):
        return self._call("GET", "/v2/account/activities/FILL")


class StubBroker:
    """Offline venue with scripted outcomes per order. Same method names as AlpacaPaperClient.

    scenario per submitted order (set via script[coid] or default): 'full', ('partial', fraction), 'zero',
    'reject' (accepted then venue status rejected), 'reject_422' (definitive refusal, no order), 'http_500' and
    'malformed' (order accepted and filled, response uncertain), 'conn_refused' (TransportNotSent, nothing sent),
    'timeout_accepted' (order recorded, client sees TransportUncertain), 'timeout_lost' (not recorded),
    ('hidden', n) (accepted+filled, client sees TransportUncertain, first n COID queries return 404),
    'dup_fill' (one fill event reported twice), 'shrink' (cumulative later reported lower), 'over_report'
    (venue cumulative filled_qty exceeds the fills it reports). Fills execute at the limit price.
    fee_rate applies to fills (paper fees UNVERIFIED: 0); fee_in_btc=True charges BUY fees in BTC (Alpaca docs).
    """

    def __init__(self, cash, btc=Fraction(0), fee_rate=Fraction(0), default="full", fee_in_btc=False, *, symbol="BTC/USD"):
        self.symbol = symbol
        self.cash, self.btc, self.fee_rate, self.default = Fraction(cash), Fraction(btc), Fraction(fee_rate), default
        self.fee_in_btc = fee_in_btc
        self.other_positions = []            # e.g. [{"symbol": "ETHUSD", "asset_class": "crypto", "qty": "1"}]
        self.padding_orders = []             # unrelated historical orders (truncation tests)
        self.orders, self.fills, self.script, self.calls, self._n, self.hidden = {}, [], {}, [], 0, {}
        self.touch = None                    # optional (bid, ask): IOC fills only if marketable at the touch

    def _fill(self, o, qf):
        self._n += 1
        p = Fraction(o["limit_price"])
        fee = qf * p * self.fee_rate
        fee_btc = Fraction(0)
        if o["side"] == "buy" and self.fee_in_btc:
            fee_btc = qf * self.fee_rate; fee = Fraction(0)
            self.cash -= qf * p; self.btc += qf - fee_btc
        elif o["side"] == "buy":
            self.cash -= qf * p + fee; self.btc += qf
        else:
            self.cash += qf * p - fee; self.btc -= qf
        f = {"id": f"F{self._n}", "order_id": o["id"], "client_order_id": o["client_order_id"], "qty": str(qf),
             "price": str(p), "side": o["side"], "fee_usd": str(fee), "fee_btc": str(fee_btc)}
        self.fills.append(f)
        o["filled_qty"] = str(Fraction(o["filled_qty"]) + qf)
        return f

    def submit_order(self, body, send_gate=None):
        if send_gate is not None:                                      # EAR-0024 (CX-01): the stub's "first byte"
            why = send_gate()
            if why:
                raise TransportNotSent("send gate: " + "; ".join(why))
        if body["symbol"] != self.symbol:
            raise TransportNotSent("stub instrument mismatch")
        self.calls.append(("submit", body["client_order_id"]))
        coid = body["client_order_id"]
        if any(o["client_order_id"] == coid for o in self.orders.values()):
            return {"_http": 422, "message": "client_order_id must be unique"}
        sc = self.script.get(coid, self.default)
        if sc == "timeout_lost":
            raise TransportUncertain("timeout; order never reached venue")
        if sc == "conn_refused":
            raise TransportNotSent("connection refused before send")
        if sc == "reject_422":
            return {"_http": 422, "code": 42210000, "message": "qty must be >= min_order_size"}
        if sc == "unknown_403":
            return {"_http": 403, "message": "request blocked"}            # no recognised code -> UNCERTAIN
        if self.touch is not None and sc == "full":
            bid, ask = map(Fraction, self.touch); L = Fraction(body["limit_price"])
            if (body["side"] == "buy" and L < ask) or (body["side"] == "sell" and L > bid):
                sc = "zero"                                            # IOC not marketable: nothing fills
        oid = f"O{len(self.orders) + 1}"
        o = dict(body, id=oid, status="new", filled_qty="0")
        self.orders[oid] = o
        q = Fraction(body["qty"])
        if sc == "reject":
            o["status"] = "rejected"; return dict(o, _http=200)
        if isinstance(sc, tuple) and sc[0] == "hidden":
            self.hidden[coid] = sc[1]
        if sc in ("full", "timeout_accepted", "dup_fill", "shrink", "http_500", "malformed", "over_report") or \
                (isinstance(sc, tuple) and sc[0] == "hidden"):
            self._fill(o, q); o["status"] = "filled"
            if sc == "over_report":
                o["_over"] = True
            if sc == "dup_fill":
                self.fills.append(dict(self.fills[-1]))
            if sc == "shrink":
                o["_shrink"] = True
        elif isinstance(sc, tuple) and sc[0] == "partial":
            self._fill(o, q * Fraction(sc[1])); o["status"] = "canceled"   # IOC remainder canceled [UNV on paper]
        elif sc == "zero":
            o["status"] = "canceled"
        if sc == "timeout_accepted" or (isinstance(sc, tuple) and sc[0] == "hidden"):
            raise TransportUncertain("timeout after send; venue accepted")
        if sc == "http_500":
            return {"_http": 500, "message": "internal error"}
        if sc == "malformed":
            return "<html>bad gateway</html>"
        return dict(o, _http=200)

    def get_order_by_coid(self, coid):
        self.calls.append(("query", coid))
        if self.hidden.get(coid, 0) > 0:
            self.hidden[coid] -= 1
            return {"_http": 404, "message": "order not found"}
        for o in self.orders.values():
            if o["client_order_id"] == coid:
                out = dict(o, _http=200)
                if o.get("_shrink"):
                    out["filled_qty"] = str(Fraction(o["filled_qty"]) / 2)
                if o.get("_over"):
                    out["filled_qty"] = str(Fraction(o["filled_qty"]) * 2)
                return out
        return {"_http": 404, "message": "order not found"}

    def list_open_orders(self):
        return [o for o in self.orders.values() if o["status"] not in TERMINAL]

    LISTING_LIMIT = 500

    def list_all_orders(self, after_iso=None, limit=LISTING_LIMIT):
        rows = [o for o in self.orders.values() if self.hidden.get(o["client_order_id"], 0) == 0]
        rows = list(self.padding_orders) + rows
        return rows[-limit:] if len(rows) > limit else rows

    def get_account(self):
        return {"cash": str(self.cash), "trading_blocked": False, "crypto_status": "ACTIVE", "multiplier": "1",
                "shorting_enabled": False}

    def get_positions(self):
        rows = [{"symbol": self.symbol.replace("/", ""), "asset_class": "crypto", "qty": str(self.btc)}] if self.btc else []
        return rows + list(self.other_positions)

    def get_fills(self):
        return list(self.fills)
