"""Strike I-3 Front A: read-only HTTPS transport (stdlib http.client). GET-ONLY BY CONSTRUCTION.

Structural properties (each has a direct test in tests_i/test_transport_preflight.py):
- The only HTTP method this module can emit is the literal "GET" passed to http.client; no request body is ever sent.
  There is no POST/DELETE code path to disable: one does not exist in this module (AST-checked).
- Every URL is checked by readonly_guard() BEFORE a connection object is created: HTTPS only, port 443, no userinfo,
  exactly paper-api.alpaca.markets (allowlisted read paths) or data.alpaca.markets (crypto bars / latest quotes).
  The live trading host api.alpaca.markets and every other host are refused.
- Credentials are attached by the transport itself, and ONLY when the host is the paper host. Caller-supplied secret
  headers are refused. Credentials are never returned, recorded or printed (redacted request records only).
- Redirects are never followed (http.client does not follow; a 3xx is classified REDIRECT_REFUSED, Location ignored).
- Proxy environment variables are not consulted (http.client direct connection): credentials cannot go to a proxy.
- Failure classification: connect() failure -> UNREACHABLE (nothing sent); failure after the request began ->
  TRANSPORT_UNCERTAIN; a short or oversized body -> INCOMPLETE_RESPONSE; 401/403 AUTH_FAILED; 404 NOT_FOUND;
  429 RATE_LIMITED; 5xx SERVER_ERROR; other 4xx CLIENT_ERROR; unparseable 2xx body MALFORMED; else OK.
"""
import hashlib, http.client, json, socket, ssl, time
from dataclasses import dataclass, field
from urllib.parse import urlsplit

from .broker import PAPER_HOST, LIVE_HOST, SECRET_HEADERS, EndpointRefused, redact

DATA_HOST = "data.alpaca.markets"
PAPER_READ_PATHS = ("/v2/account", "/v2/positions", "/v2/orders", "/v2/orders:by_client_order_id", "/v2/assets",
                    "/v2/account/activities")
DATA_READ_PATHS = ("/v1beta3/crypto/us/bars", "/v1beta3/crypto/us/latest/quotes")
MAX_BYTES = 32 * 1024 * 1024
CLASSES = ("OK", "AUTH_FAILED", "NOT_FOUND", "RATE_LIMITED", "SERVER_ERROR", "CLIENT_ERROR", "REDIRECT_REFUSED",
           "MALFORMED", "INCOMPLETE_RESPONSE", "UNREACHABLE", "TRANSPORT_UNCERTAIN")
KEPT_HEADERS = ("content-type", "content-length", "x-request-id", "x-ratelimit-limit", "x-ratelimit-remaining",
                "x-ratelimit-reset", "date")


def _path_ok(path, allowed):
    return any(path == p or path.startswith(p + "/") for p in allowed)


def readonly_guard(method, url):
    """Refuses everything except GET to the two allowlisted read surfaces. Returns the host."""
    if method != "GET":
        raise EndpointRefused(f"{method!r} refused: read-only transport")
    u = urlsplit(url)
    if u.scheme != "https":
        raise EndpointRefused(f"scheme {u.scheme!r} refused")
    if u.username or u.password or u.port not in (None, 443):
        raise EndpointRefused("userinfo / non-443 port refused")
    if u.hostname == LIVE_HOST:
        raise EndpointRefused("LIVE host refused: paper only")
    if u.hostname == PAPER_HOST and _path_ok(u.path, PAPER_READ_PATHS):
        return PAPER_HOST
    if u.hostname == DATA_HOST and _path_ok(u.path, DATA_READ_PATHS):
        return DATA_HOST
    raise EndpointRefused(f"{u.hostname!r} {u.path!r} not on the read-only allowlist")


def classify(status, complete=True, body=None, parsed=True):
    if not complete:
        return "INCOMPLETE_RESPONSE"
    if 300 <= status < 400:
        return "REDIRECT_REFUSED"
    if status in (401, 403):
        return "AUTH_FAILED"
    if status == 404:
        return "NOT_FOUND"
    if status == 429:
        return "RATE_LIMITED"
    if status >= 500:
        return "SERVER_ERROR"
    if 400 <= status < 500:
        return "CLIENT_ERROR"
    if 200 <= status < 300:
        return "OK" if parsed else "MALFORMED"
    return "MALFORMED"


@dataclass
class Response:
    url: str
    cls: str
    status: int = None
    body: object = None                    # parsed JSON (OK / error bodies when parseable), else None
    sha256: str = ""                       # of the raw body bytes as received
    n_bytes: int = 0
    headers: dict = field(default_factory=dict)
    error: str = ""
    elapsed_ms: float = None               # wall time of the request (acquisition latency)
    received_ns: int = None                # local wall clock when the response was complete (clock-skew evidence)
    reason: str = ""                       # HTTP reason phrase (for the frozen V1 header artifact)
    header_fields: list = field(default_factory=list, repr=False)   # all response headers, received order
    raw: bytes = field(default=None, repr=False)                     # body bytes (never recorded)

    def record(self):
        """Redaction-safe record (no credentials ever enter a Response)."""
        return {"url": self.url, "class": self.cls, "http": self.status, "sha256": self.sha256, "bytes": self.n_bytes,
                "headers": self.headers, "error": self.error,
                "elapsed_ms": self.elapsed_ms, "received_ns": str(self.received_ns) if self.received_ns else None}


def _https_connection(host, timeout):
    return http.client.HTTPSConnection(host, 443, timeout=timeout, context=ssl.create_default_context())


class ReadOnlyTransport:
    """get(url) -> Response. connection_factory(host, timeout) is injectable for OFFLINE fixtures."""

    def __init__(self, credentials=None, timeout=15, connection_factory=_https_connection, max_bytes=MAX_BYTES):
        self._cred = dict(credentials or {})
        bad = [k for k in self._cred if k.lower() not in ("apca-api-key-id", "apca-api-secret-key")]
        if bad:
            raise ValueError("unexpected credential header(s)")
        self.timeout, self._factory, self.max_bytes = timeout, connection_factory, max_bytes
        self.log = []                                              # redacted request records
        self.responses = []                                        # response records (hash of every body)

    def get(self, url, headers=None):
        t0 = time.monotonic()
        r = self._get(url, headers)
        r.elapsed_ms = round((time.monotonic() - t0) * 1000, 1)
        r.received_ns = time.time_ns()
        self.responses.append(r.record())                          # class, status, body sha256: never credentials
        return r

    def _get(self, url, headers=None):
        host = readonly_guard("GET", url)                          # before any connection object exists
        extra = dict(headers or {})
        if any(k.lower() in SECRET_HEADERS for k in extra):
            raise EndpointRefused("caller-supplied credential headers refused")
        hdrs = dict(extra, **{"Accept": "application/json", "User-Agent": "sentinel-sl_pt_001i-preflight/1"})
        if host == PAPER_HOST:
            hdrs.update(self._cred)                                # credentials ONLY to the paper host
        u = urlsplit(url)
        target = u.path + ("?" + u.query if u.query else "")
        self.log.append({"method": "GET", "url": url, "headers": redact(hdrs)})
        conn = self._factory(host, self.timeout)
        try:
            try:
                conn.connect()
            except (OSError, ssl.SSLError, socket.timeout, http.client.HTTPException) as e:
                return Response(url, "UNREACHABLE", error=type(e).__name__)
            try:
                conn.request("GET", target, headers=hdrs)          # the ONLY method literal in this module
                r = conn.getresponse()
            except (OSError, ssl.SSLError, socket.timeout, http.client.HTTPException) as e:
                return Response(url, "TRANSPORT_UNCERTAIN", error=type(e).__name__)
            try:
                raw = r.read(self.max_bytes + 1)
                complete = len(raw) <= self.max_bytes
                cl = r.getheader("Content-Length")
                if complete and cl is not None and cl.isdigit() and int(cl) != len(raw):
                    complete = False
            except http.client.IncompleteRead as e:
                raw, complete = bytes(e.partial or b""), False
            except (OSError, socket.timeout, http.client.HTTPException) as e:
                return Response(url, "INCOMPLETE_RESPONSE", status=r.status, error=type(e).__name__)
            kept = {k: v for k, v in ((h.lower(), r.getheader(h)) for h in KEPT_HEADERS) if v is not None}
            try:
                body, parsed = json.loads(raw.decode("utf-8")), True
            except (UnicodeDecodeError, ValueError):
                body, parsed = None, False
            cls = classify(r.status, complete, raw, parsed)
            out = Response(url, cls, r.status, body if complete else None, hashlib.sha256(raw).hexdigest(), len(raw), kept)
            out.reason = getattr(r, "reason", "") or ""
            out.header_fields = list(r.getheaders()) if hasattr(r, "getheaders") else []
            out.raw = raw if complete else None
            return out
        finally:
            try:
                conn.close()
            except Exception:
                pass


# ------------------------------------------------------------------ offline fixtures
class FixtureConnection:
    """Mimics http.client.HTTPSConnection from a fixture table. fixtures: {"<host><target>": spec} where spec is
    {"status": int, "json": obj} | {"status": int, "raw": str} | {"send_error": "..."} (after the request began) | fixtures[host] = {"connect_error": ...} (connect fails) |
    {"status": int, "raw": str, "truncate": n} | {"status": 302, "headers": {"Location": ...}}.
    Records every (method, host, target, headers) it receives in `seen` (a shared list)."""

    def __init__(self, host, timeout, fixtures, seen):
        self.host, self.fixtures, self.seen = host, fixtures, seen
        self._spec = None

    def connect(self):
        pass

    def request(self, method, target, headers=None, body=None):
        self.seen.append({"method": method, "host": self.host, "target": target, "headers": dict(headers or {}),
                          "body": body})
        self._spec = self.fixtures.get(self.host + target, {"status": 404, "json": {"message": "no fixture"}})
        if "send_error" in self._spec:
            raise TimeoutError(self._spec["send_error"])

    def getresponse(self):
        return _FixtureResponse(self._spec)

    def close(self):
        pass


class _FixtureResponse:
    def __init__(self, spec):
        self.status = spec["status"]
        raw = spec["raw"].encode() if "raw" in spec else json.dumps(spec.get("json")).encode()
        self._declared = len(raw)
        if "truncate" in spec:
            raw = raw[:spec["truncate"]]
        self._raw = raw
        self._headers = dict({"Content-Type": "application/json", "Content-Length": str(self._declared)},
                             **spec.get("headers", {}))

    def read(self, n=-1):
        return self._raw if n < 0 else self._raw[:n]

    reason = "OK"

    def getheaders(self):
        return list(self._headers.items())

    def getheader(self, name, default=None):
        for k, v in self._headers.items():
            if k.lower() == name.lower():
                return v
        return default


def fixture_factory(fixtures, seen):
    def make(host, timeout):
        conn = FixtureConnection(host, timeout, fixtures, seen)
        if "connect_error" in fixtures.get(host, {}):
            def fail():
                raise ConnectionRefusedError(fixtures[host]["connect_error"])
            conn.connect = fail
        return conn
    return make
