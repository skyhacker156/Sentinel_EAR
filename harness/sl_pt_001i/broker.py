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


class TransportUncertain(IOError):
    """The request may or may not have reached the venue (timeout / connection reset after send began)."""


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


def refuse_transport(method, url, headers, body):
    raise NotAuthorized("authenticated broker connectivity is not authorised (Strike I-1: offline only)")


class AlpacaPaperClient:
    """Builds Alpaca paper requests and sends them through an injected transport (default: refuse)."""

    def __init__(self, transport=refuse_transport, auth_headers=None):
        self.transport = transport
        self._auth = auth_headers or {}

    def _call(self, method, path, body=None):
        url = "https://" + PAPER_HOST + path
        guard(method, url)                                   # before any I/O
        headers = dict(self._auth, **{"Accept": "application/json", "Content-Type": "application/json"})
        payload = None if body is None else json.dumps(body, separators=(",", ":"), sort_keys=True).encode()
        return self.transport(method, url, headers, payload)

    @staticmethod
    def order_body(coid, side, qty, limit_price, symbol="BTC/USD", tif="ioc"):
        if side not in ("buy", "sell"):
            raise ValueError("side must be buy or sell")
        return {"symbol": symbol, "qty": str(qty), "side": side, "type": "limit", "time_in_force": tif,
                "limit_price": str(limit_price), "client_order_id": coid}

    def submit_order(self, body):
        return self._call("POST", "/v2/orders", body)

    def get_order_by_coid(self, coid):
        return self._call("GET", "/v2/orders:by_client_order_id?client_order_id=" + coid)

    def list_open_orders(self):
        return self._call("GET", "/v2/orders?status=open")

    def get_account(self):
        return self._call("GET", "/v2/account")

    def get_positions(self):
        return self._call("GET", "/v2/positions")

    def get_fills(self):
        return self._call("GET", "/v2/account/activities/FILL")


class StubBroker:
    """Offline venue with scripted outcomes per order. Same method names as AlpacaPaperClient.

    scenario per submitted order (set via script[coid] or default): 'full', ('partial', fraction), 'zero',
    'reject', 'timeout_accepted' (order recorded, client sees TransportUncertain), 'timeout_lost' (not recorded,
    client sees TransportUncertain), 'dup_fill' (one fill event reported twice), 'shrink' (cumulative fill
    later reported lower). Fills execute at the limit price. fee_rate applies to fills (paper fees UNVERIFIED: 0).
    """

    def __init__(self, cash, btc=Fraction(0), fee_rate=Fraction(0), default="full"):
        self.cash, self.btc, self.fee_rate, self.default = Fraction(cash), Fraction(btc), Fraction(fee_rate), default
        self.orders, self.fills, self.script, self.calls, self._n = {}, [], {}, [], 0

    def _fill(self, o, qf):
        self._n += 1
        p = Fraction(o["limit_price"])
        fee = qf * p * self.fee_rate
        if o["side"] == "buy":
            self.cash -= qf * p + fee; self.btc += qf
        else:
            self.cash += qf * p - fee; self.btc -= qf
        f = {"id": f"F{self._n}", "order_id": o["id"], "client_order_id": o["client_order_id"], "qty": str(qf),
             "price": str(p), "side": o["side"], "fee_usd": str(fee)}
        self.fills.append(f)
        o["filled_qty"] = str(Fraction(o["filled_qty"]) + qf)
        return f

    def submit_order(self, body):
        self.calls.append(("submit", body["client_order_id"]))
        coid = body["client_order_id"]
        if any(o["client_order_id"] == coid for o in self.orders.values()):
            return {"_http": 422, "message": "client_order_id must be unique"}
        sc = self.script.get(coid, self.default)
        if sc == "timeout_lost":
            raise TransportUncertain("timeout; order never reached venue")
        oid = f"O{len(self.orders) + 1}"
        o = dict(body, id=oid, status="new", filled_qty="0")
        self.orders[oid] = o
        q = Fraction(body["qty"])
        if sc == "reject":
            o["status"] = "rejected"; return dict(o, _http=200)
        if sc in ("full", "timeout_accepted", "dup_fill", "shrink"):
            self._fill(o, q); o["status"] = "filled"
            if sc == "dup_fill":
                self.fills.append(dict(self.fills[-1]))
            if sc == "shrink":
                o["_shrink"] = True
        elif isinstance(sc, tuple) and sc[0] == "partial":
            self._fill(o, q * Fraction(sc[1])); o["status"] = "canceled"   # IOC remainder canceled [UNV on paper]
        elif sc == "zero":
            o["status"] = "canceled"
        if sc == "timeout_accepted":
            raise TransportUncertain("timeout after send; venue accepted")
        return dict(o, _http=200)

    def get_order_by_coid(self, coid):
        self.calls.append(("query", coid))
        for o in self.orders.values():
            if o["client_order_id"] == coid:
                out = dict(o, _http=200)
                if o.get("_shrink"):
                    out["filled_qty"] = str(Fraction(o["filled_qty"]) / 2)
                return out
        return {"_http": 404, "message": "order not found"}

    def list_open_orders(self):
        return [o for o in self.orders.values() if o["status"] not in TERMINAL]

    def get_account(self):
        return {"cash": str(self.cash), "trading_blocked": False, "crypto_status": "ACTIVE", "multiplier": "1",
                "shorting_enabled": False}

    def get_positions(self):
        return [{"symbol": "BTCUSD", "qty": str(self.btc)}] if self.btc else []

    def get_fills(self):
        return list(self.fills)
