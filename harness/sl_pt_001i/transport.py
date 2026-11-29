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
                kept = {k: v for k, v in ((h.lower(), r.getheader(h)) for h in KEPT_HEADERS) if v is not None}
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
                # I9-G01: the status line and headers were already received; a failed body read must not discard a
                # Retry-After or rate-limit instruction
                return Response(url, "INCOMPLETE_RESPONSE", status=r.status, error=type(e).__name__, headers=kept)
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
        self._read_error = spec.get("read_error")

    def read(self, n=-1):
        if self._read_error:
            raise socket.timeout(self._read_error)                  # status and headers arrived; the body did not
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
NS = 1_000_000_000
TRANSIENT = ("RATE_LIMITED", "SERVER_ERROR", "UNREACHABLE", "TRANSPORT_UNCERTAIN", "INCOMPLETE_RESPONSE")


class PoliteTransport:
    """Wraps a ReadOnlyTransport (GET only, unchanged guard).

    Required waits (Retry-After, X-RateLimit-Reset at the reserve, 2 s / 4 s backoff) become a COOLDOWN that is
    retained across calls and across observation slots (I7-G02). No request is sent while a cooldown is active: the
    wait is honoured in full when it fits (<= max_wait_s and leaves min_request_s before the deadline), otherwise the
    request is NOT sent and recorded as NOT_SENT_REQUIRED_WAIT_EXCEEDS_ALLOWANCE (I6-G01; never truncated).

    Deadlines (I7-G03): `deadline_ns` is a REQUEST-START deadline, checked before every network operation; a
    request is started only with at least min_request_s left, and its socket timeout is capped at the time left.
    The socket timeout bounds each blocking operation; it does NOT guarantee that a whole request ends by the
    deadline. Callers must therefore also reject observations whose cutoff falls after their admissible window."""

    NOT_SENT_DEADLINE = "NOT_SENT_DEADLINE"
    NOT_SENT_WAIT = "NOT_SENT_REQUIRED_WAIT_EXCEEDS_ALLOWANCE"

    def __init__(self, inner, clock, sleeper, deadline_ns=None, max_retries=2, max_wait_s=30, reserve=3, min_request_s=1.0,
                 mono=None):
        # I8-G05: elapsed-time limits (deadline, cooldown) run on MONOTONIC time; wall time only maps the caller's
        # wall-clock deadline and HTTP wall times (Retry-After date, X-RateLimit-Reset) onto it, once, when received.
        self.inner, self.clock, self.sleep, self.mono = inner, clock, sleeper, (mono or clock)
        self.max_retries, self.max_wait_s, self.reserve = max_retries, max_wait_s, reserve
        self.min_request_s, self.base_timeout = min_request_s, getattr(inner, "timeout", None)
        self.events, self._cooldown_mono, self.cooldown_why = [], None, None
        self._deadline_wall = self._deadline_mono = None
        self.deadline_ns = deadline_ns

    @property
    def deadline_ns(self):
        return self._deadline_wall

    @deadline_ns.setter
    def deadline_ns(self, wall_ns):
        self._deadline_wall = wall_ns
        self._deadline_mono = None if wall_ns is None else self.mono() + (int(wall_ns) - self.clock())

    @property
    def cooldown_until_ns(self):
        """Wall-time view of the active cooldown (for records only)."""
        return None if self._cooldown_mono is None else self.clock() + (self._cooldown_mono - self.mono())

    @property
    def responses(self):
        return self.inner.responses

    @property
    def log(self):
        return self.inner.log

    def _remaining_s(self):
        return None if self._deadline_mono is None else (self._deadline_mono - self.mono()) / 1e9

    def _fits(self, wait_s):
        """A wait is allowed only if it is within max_wait_s AND leaves at least min_request_s before the deadline."""
        rem = self._remaining_s()
        return wait_s <= self.max_wait_s and (rem is None or wait_s + self.min_request_s <= rem)

    def _not_sent(self, url, cls, why):
        self.events.append({"action": cls, "why": why, "url": url})
        r = Response(url=url, cls=cls, error=why)
        self.inner.responses.append(r.record())
        return r

    def _set_cooldown(self, wait_s, why):
        until = self.mono() + int(max(0.0, wait_s) * NS)
        if self._cooldown_mono is None or until > self._cooldown_mono:
            self._cooldown_mono, self.cooldown_why = until, why

    def _honour_cooldown(self, url):
        """Returns None when the request may proceed (after waiting out the cooldown in full), else a NOT_SENT record.
        A sleep that returns early never shortens the cooldown; after three short sleeps the request is held."""
        for _ in range(3):
            if self._cooldown_mono is None:
                return None
            need = (self._cooldown_mono - self.mono()) / 1e9
            if need <= 0:
                self._cooldown_mono = self.cooldown_why = None
                return None
            if not self._fits(need):
                return self._not_sent(url, self.NOT_SENT_WAIT, f"{self.cooldown_why}; {need:.1f} s of required wait remain")
            self.events.append({"wait_s": round(need, 3), "why": self.cooldown_why})
            self.sleep(need)
        if self._cooldown_mono is not None and self.mono() < self._cooldown_mono:
            return self._not_sent(url, self.NOT_SENT_WAIT, f"{self.cooldown_why}; sleeper returned early")
        self._cooldown_mono = self.cooldown_why = None
        return None

    def retry_after_s(self, value):
        """Retry-After as delay-seconds or an HTTP-date (RFC 9110 section 10.2.3); None if unusable (I8-G06)."""
        if value is None:
            return None
        v = str(value).strip()
        if v.isdigit():
            return float(int(v))
        try:
            from email.utils import parsedate_to_datetime
            dt = parsedate_to_datetime(v)
            return max(0.0, dt.timestamp() - self.clock() / 1e9) if dt.tzinfo is not None else None
        except (TypeError, ValueError, IndexError, OverflowError):
            return None

    def _send(self, url, headers):
        rem = self._remaining_s()                                   # request-start deadline, before EVERY operation
        if rem is not None and rem < self.min_request_s:
            return self._not_sent(url, self.NOT_SENT_DEADLINE, f"{max(rem, 0):.3f} s left before the deadline")
        if rem is not None and self.base_timeout is not None:
            self.inner.timeout = max(0.5, min(self.base_timeout, rem))   # per-operation bound, not an absolute one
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
        if rem is not None and rem <= self.reserve and reset:
            self._set_cooldown(reset - self.clock() / 1e9 + 0.5, "rate-limit reserve reached; waiting for reset")

    def get(self, url, headers=None):
        backoff = (2, 4, 8)
        r = None
        for k in range(self.max_retries + 1):
            held = self._honour_cooldown(url)                       # I7-G02: a cooldown is never skipped
            if held is not None:
                return held
            r = self._send(url, headers)
            if r.cls.startswith("NOT_SENT"):
                return r
            self._note_limits(r)
            if r.cls not in TRANSIENT:
                return r
            h = r.headers or {}
            ra = self.retry_after_s(h.get("retry-after"))
            if ra is not None:
                wait, why = ra, f"{r.cls}: Retry-After {h.get('retry-after')}"
            elif r.cls == "RATE_LIMITED" and h.get("x-ratelimit-reset", "").isdigit():
                wait, why = max(0.0, int(h["x-ratelimit-reset"]) - self.clock() / 1e9 + 0.5), f"{r.cls}: until X-RateLimit-Reset"
            else:
                wait, why = float(backoff[k]), f"{r.cls}: backoff"
            self._set_cooldown(wait, why)                           # retained even if this call gives up (any class)
            if k == self.max_retries:
                return r
            if not self._fits(wait):                                # I6-G01: never truncate, never retry early
                self.events.append({"action": "NOT_RETRIED", "required_wait_s": round(wait, 3), "why": why,
                                    "remaining_s": None if self._remaining_s() is None else round(self._remaining_s(), 3),
                                    "max_wait_s": self.max_wait_s, "url": url})
                return r
        return r
