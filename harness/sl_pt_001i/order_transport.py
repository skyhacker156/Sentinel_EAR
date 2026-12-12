"""Strike I-4 §3: the PAPER-ONLY ORDER-CAPABLE transport and the broker adapter the engine uses.

STRUCTURAL SEPARATION. This is the only module in sl_pt_001i that can emit a POST. It is never imported by the
read-only modules (transport, preflight, longitudinal, radar, acquisition, opportunity): an AST test enforces it.
Methods: GET and POST only. DELETE is refused (IOC orders need no cancel), so this transport cannot cancel.
Every request passes broker.guard() (HTTPS, exactly paper-api.alpaca.markets, allowlisted paths) BEFORE a
connection object exists; the live host api.alpaca.markets is refused. No redirects, no proxies.

FAILURE MAPPING (engine contract): connect() failure -> TransportNotSent (nothing sent); any failure after the request
began -> TransportUncertain; a response that cannot be parsed -> {"_http": status, "_malformed": True}, which the
engine classifies UNCERTAIN (AMBIGUOUS) for a submit. Reads that do not return a complete, well-formed answer raise
BrokerReadError: the engine treats the state as unknown and kills or refuses, never as empty.

RESPONSE ADAPTATION [OBS: Alpaca docs; UNV on paper until the first live call]:
- order objects: id, client_order_id, status, filled_qty, ... (plus _http);
- FILL activities carry order_id but not client_order_id: the adapter maps order_id -> COID from order objects it
  has seen for this session's COIDs (submit and by-COID reads). Unmapped fills are reported, never attributed.
- crypto fees post at end of day [OBS docs, UNV paper]: fills are applied with fee 0; any later fee posting shows
  up as an L-2 cash/position difference, which halts. Accounting finality stays open.
"""
import hashlib, http.client, json, socket, ssl
from urllib.parse import urlsplit

from .broker import (guard, PAPER_HOST, TransportNotSent, TransportUncertain, EndpointRefused, BrokerReadError,
                     redact, AlpacaPaperClient)

ORDER_METHODS = frozenset({"GET", "POST"})
MAX_BYTES = 8 * 1024 * 1024
from .paper_pair import pair
BTC_SYMBOLS = ("BTC/USD", "BTCUSD")


def _https_connection(host, timeout):
    return http.client.HTTPSConnection(host, 443, timeout=timeout, context=ssl.create_default_context())


def adapt(status, raw, complete=True):
    """HTTP status + body bytes -> the engine's shapes: list (2xx list), dict with _http, or a malformed marker."""
    try:
        doc = json.loads(raw.decode("utf-8")) if complete else None
    except (UnicodeDecodeError, ValueError):
        doc = None
    if isinstance(doc, list) and 200 <= status < 300:
        return doc
    if isinstance(doc, dict):
        return dict(doc, _http=status)
    return {"_http": status, "_malformed": True}


class SendGateRefused(Exception):
    """Raised by _GatedSocket BEFORE any application byte is written: zero-byte transmission is established."""


class _GatedSocket:
    """EAR-0025 (CX-01): wraps the connected (TLS) socket. The FIRST application-byte write (sendall/send), which
    http.client performs only after serializing the request, runs the one-shot gate; a refusal raises before any
    byte reaches the socket. Every other attribute is delegated unchanged (makefile, close, settimeout, ...)."""

    def __init__(self, sock, gate):
        self._sock, self._gate, self.bytes_attempted = sock, gate, False

    def _check(self):
        if not self.bytes_attempted:
            why = self._gate()
            if why:
                raise SendGateRefused("send gate: " + "; ".join(why))
            self.bytes_attempted = True                                # from here on, bytes may have left

    def sendall(self, data, *a, **k):
        self._check(); return self._sock.sendall(data, *a, **k)

    def send(self, data, *a, **k):
        self._check(); return self._sock.send(data, *a, **k)

    def __getattr__(self, name):
        return getattr(self._sock, name)


class PaperOrderTransport:
    """transport(method, url, headers, body) as used by AlpacaPaperClient. Records redacted request logs."""

    def __init__(self, timeout=10, connection_factory=_https_connection, max_bytes=MAX_BYTES):
        self.timeout, self._factory, self.max_bytes = timeout, connection_factory, max_bytes
        self.log = []

    def __call__(self, method, url, headers, body, send_gate=None):
        if method not in ORDER_METHODS:
            raise EndpointRefused(f"{method!r} refused: order transport is GET/POST only (no cancel)")
        guard(method, url)                                             # before any connection object exists
        u = urlsplit(url)
        if u.hostname != PAPER_HOST:
            raise EndpointRefused("paper host only")
        target = u.path + ("?" + u.query if u.query else "")
        self.log.append({"method": method, "url": url, "headers": redact(headers),
                         "body_sha256": hashlib.sha256(body).hexdigest() if body else None})
        conn = self._factory(u.hostname, self.timeout)
        try:
            try:
                conn.connect()
            except (OSError, ssl.SSLError, socket.timeout, http.client.HTTPException) as e:
                raise TransportNotSent(f"connect failed: {type(e).__name__}") from None
            gated = None
            if send_gate is not None:                                  # EAR-0025 (CX-01): the gate sits at the
                if getattr(conn, "sock", None) is not None:            # FIRST application-byte write (after TLS
                    gated = conn.sock = _GatedSocket(conn.sock, send_gate)   # setup and request serialization)
                else:                                                  # socketless test doubles: gate now, before
                    why = send_gate()                                  # request() is called at all
                    if why:
                        raise TransportNotSent("send gate: " + "; ".join(why))
            try:
                conn.request(method, target, body=body, headers=headers)
                r = conn.getresponse()
                raw = r.read(self.max_bytes + 1)
            except SendGateRefused as e:                               # zero bytes written: NOT_SENT
                raise TransportNotSent(str(e)) from None
            except (OSError, ssl.SSLError, socket.timeout, http.client.HTTPException) as e:
                if gated is not None and not gated.bytes_attempted:    # failed before the first byte: still zero
                    raise TransportNotSent(f"before first byte: {type(e).__name__}") from None
                raise TransportUncertain(f"after send began: {type(e).__name__}") from None
            complete = len(raw) <= self.max_bytes
            cl = r.getheader("Content-Length")
            if complete and cl is not None and cl.isdigit() and int(cl) != len(raw):
                complete = False
            return adapt(r.status, raw, complete)
        finally:
            try:
                conn.close()
            except Exception:
                pass


class AlpacaPaperBroker:
    """The engine's broker contract over AlpacaPaperClient. Read failures raise BrokerReadError."""
    LISTING_LIMIT = 500

    def __init__(self, client, *, symbol="BTC/USD", asset_id=""):
        self.symbol, self.asset_id = pair(symbol, asset_id)
        self.aliases = (symbol, symbol.replace("/", ""))
        self.c = client
        self.order_ids = {}                                            # venue order id -> COID (this session's)

    def _note(self, o):
        if isinstance(o, dict) and o.get("id") and o.get("client_order_id"):
            if self.asset_id and (o.get("asset_id") != self.asset_id or o.get("symbol") not in self.aliases):
                raise TransportUncertain("paper order acknowledgement identity mismatch")
            self.order_ids[o["id"]] = o["client_order_id"]

    def _read(self, fn, what):
        try:
            return fn()
        except (TransportNotSent, TransportUncertain) as e:
            raise BrokerReadError(f"{what}: {e}") from None

    def _list(self, r, what):
        if isinstance(r, list):
            return r
        raise BrokerReadError(f"{what}: HTTP {r.get('_http') if isinstance(r, dict) else '?'}")

    def submit_order(self, body, send_gate=None):
        if body.get("symbol") != self.symbol or (self.asset_id and
                (send_gate is None or body.get("type") != "limit" or body.get("time_in_force") != "ioc"
                 or body.get("side") not in ("buy", "sell"))):
            raise TransportNotSent("paper order outside selected instrument or release")
        r = self.c.submit_order(body, send_gate=send_gate)                                  # Transport* exceptions propagate to the engine
        if self.asset_id and isinstance(r,dict) and r.get("_http") in (200,201) and (
                not r.get("id") or r.get("client_order_id") != body.get("client_order_id")):
            raise TransportUncertain("paper acknowledgement lacks matching order identity")
        self._note(r)
        return r

    def get_order_by_coid(self, coid):
        try:
            r = self.c.get_order_by_coid(coid)
        except (TransportNotSent, TransportUncertain) as e:
            return {"_http": None, "error": str(e)}                    # unknown: the engine keeps it AMBIGUOUS
        if not isinstance(r, dict):
            return {"_http": None, "_malformed": True}
        if r.get("_http") == 200 and not r.get("_malformed"):
            if r.get("client_order_id") != coid or r.get("symbol") not in self.aliases or (
                    self.asset_id and r.get("asset_id") != self.asset_id):
                return {"_http": None, "error": "by-COID read returned a different COID or instrument"}
            self._note(r)
        return r

    def list_open_orders(self):
        return self._list(self._read(self.c.list_open_orders, "open orders"), "open orders")

    def list_all_orders(self, after_iso=None, limit=LISTING_LIMIT):
        try:
            r = self.c.list_all_orders(after_iso=after_iso, limit=limit)
        except (TransportNotSent, TransportUncertain) as e:
            return {"_http": None, "error": str(e)}                    # not a list: inconclusive for the engine
        for o in r if isinstance(r, list) else []:
            if (str(o.get("client_order_id", "")).startswith("SL1I-")
                    and o.get("symbol") in self.aliases and (not self.asset_id or o.get("asset_id")==self.asset_id)):
                self._note(o)
        return r

    def get_account(self):
        r = self._read(self.c.get_account, "account")
        if not (isinstance(r, dict) and r.get("_http") == 200 and "cash" in r and not r.get("_malformed")):
            raise BrokerReadError(f"account: HTTP {r.get('_http') if isinstance(r, dict) else '?'}")
        return r

    def get_positions(self):
        return self._list(self._read(self.c.get_positions, "positions"), "positions")

    def get_fills(self):
        rows = self._list(self._read(lambda: self.c._call("GET", "/v2/account/activities/FILL?direction=desc&page_size=100"),
                                     "fill activities"), "fill activities")
        out = []
        for a in rows:
            if a.get("symbol") not in self.aliases or (self.asset_id and a.get("asset_id",self.asset_id) != self.asset_id):
                if a.get("order_id") in self.order_ids:
                    raise BrokerReadError("fill instrument differs from order")
                continue
            out.append({"id": a.get("id"), "order_id": a.get("order_id"), "client_order_id": self.order_ids.get(a.get("order_id")),
                        "qty": a.get("qty"), "price": a.get("price"), "side": a.get("side"),
                        "fee_usd": "0", "fee_btc": "0", "transaction_time": a.get("transaction_time")})
        return out


def paper_broker(credentials, connection_factory=_https_connection, *, symbol="BTC/USD", asset_id=""):
    """The order-capable broker for attended Mode A. credentials: {"APCA-API-KEY-ID": .., "APCA-API-SECRET-KEY": ..}."""
    t = PaperOrderTransport(connection_factory=connection_factory)
    return AlpacaPaperBroker(AlpacaPaperClient(transport=t, auth_headers=dict(credentials)), symbol=symbol, asset_id=asset_id), t
