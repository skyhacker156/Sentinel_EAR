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
                "x-ratelimit-reset", "date", "retry-after")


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


# ------------------------------------------------------------------ bounded, polite retries (Strike I-6)
TRANSIENT = ("RATE_LIMITED", "SERVER_ERROR", "UNREACHABLE", "TRANSPORT_UNCERTAIN", "INCOMPLETE_RESPONSE")


class PoliteTransport:
    """Wraps a ReadOnlyTransport (GET only, unchanged guard). Transient failures are retried at most `max_retries`
    times. A required wait (Retry-After when given, else X-RateLimit-Reset, else 2 s then 4 s) is honoured IN FULL or
    not at all: when it exceeds `max_wait_s` or the time left before the deadline, the request is NOT retried
    (I6-G01; a wait is never truncated and followed by a premature request). The deadline is checked BEFORE every
    network operation, and a request's socket timeout never reaches past it (I6-G02). A request that is not sent is
    recorded as a NOT_SENT_* response record; nothing is silently dropped. When X-RateLimit-Remaining falls to
    `reserve` or below, the next request waits for the reset, under the same rule. Every decision is in `events`."""

    NOT_SENT_DEADLINE = "NOT_SENT_DEADLINE"
    NOT_SENT_WAIT = "NOT_SENT_REQUIRED_WAIT_EXCEEDS_ALLOWANCE"

    def __init__(self, inner, clock, sleeper, deadline_ns=None, max_retries=2, max_wait_s=30, reserve=3, min_request_s=1.0):
        self.inner, self.clock, self.sleep = inner, clock, sleeper
        self.deadline_ns, self.max_retries, self.max_wait_s, self.reserve = deadline_ns, max_retries, max_wait_s, reserve
        self.min_request_s, self.base_timeout = min_request_s, getattr(inner, "timeout", None)
        self.events, self._reset_at = [], None

    @property
    def responses(self):
        return self.inner.responses

    @property
    def log(self):
        return self.inner.log

    def _remaining_s(self):
        return None if self.deadline_ns is None else (self.deadline_ns - self.clock()) / 1e9

    def _fits(self, wait_s):
        """A wait is allowed only if it is within max_wait_s AND leaves at least min_request_s before the deadline."""
        rem = self._remaining_s()
        return wait_s <= self.max_wait_s and (rem is None or wait_s + self.min_request_s <= rem)

    def _not_sent(self, url, cls, why):
        self.events.append({"action": cls, "why": why, "url": url})
        r = Response(url=url, cls=cls, error=why)
        self.inner.responses.append(r.record())
        return r

    def _send(self, url, headers):
        rem = self._remaining_s()                                   # I6-G02: checked before EVERY network operation
        if rem is not None and rem < self.min_request_s:
            return self._not_sent(url, self.NOT_SENT_DEADLINE, f"{max(rem, 0):.3f} s left before the deadline")
        if rem is not None and self.base_timeout is not None:
            self.inner.timeout = max(0.5, min(self.base_timeout, rem))   # the request cannot outlive the deadline
        try:
            return self.inner.get(url, headers)
        finally:
            if self.base_timeout is not None:
                self.inner.timeout = self.base_timeout

    def _note_limits(self, r):
        h = r.headers or {}
        try:
            rem = int(h.get("x-ratelimit-remaining")) if h.get("x-ratelimit-remaining") is not None else None
            reset = int(h.get("x-ratelimit-reset")) if h.get("x-ratelimit-reset") is not None else None
        except ValueError:
            rem = reset = None
        self._reset_at = reset if (rem is not None and rem <= self.reserve and reset) else None

    def get(self, url, headers=None):
        if self._reset_at:
            need = max(0.0, self._reset_at - self.clock() / 1e9 + 0.5)
            if not self._fits(need):
                return self._not_sent(url, self.NOT_SENT_WAIT, f"rate-limit reserve reached; reset needs {need:.1f} s")
            self.events.append({"wait_s": round(need, 3), "why": "rate-limit reserve reached; waiting for reset"})
            if need > 0:
                self.sleep(need)
            self._reset_at = None
        backoff = (2, 4, 8)
        for k in range(self.max_retries + 1):
            r = self._send(url, headers)
            if r.cls.startswith("NOT_SENT"):
                return r
            self._note_limits(r)
            if r.cls not in TRANSIENT or k == self.max_retries:
                return r
            h = r.headers or {}
            ra = h.get("retry-after")
            if ra and str(ra).strip().isdigit():
                wait, why = float(int(ra)), f"{r.cls}: Retry-After {ra}"
            elif r.cls == "RATE_LIMITED" and h.get("x-ratelimit-reset", "").isdigit():
                wait, why = max(0.0, int(h["x-ratelimit-reset"]) - self.clock() / 1e9 + 0.5), f"{r.cls}: until X-RateLimit-Reset"
            else:
                wait, why = float(backoff[k]), f"{r.cls}: backoff"
            if not self._fits(wait):                                # I6-G01: never truncate, never retry early
                self.events.append({"action": "NOT_RETRIED", "required_wait_s": round(wait, 3), "why": why,
                                    "remaining_s": None if self._remaining_s() is None else round(self._remaining_s(), 3),
                                    "max_wait_s": self.max_wait_s, "url": url})
                return r
            self.events.append({"wait_s": round(wait, 3), "why": why})
            if wait > 0:
                self.sleep(wait)
        return r
