"""OFC-109 F-3 reference: total-deadline HTTPS GET with provenance (Claude; AUTHOR-GENERATED reference, not integrated).

Standard library only. NOT wired into the harness and never pointed at a broker by this package; its tests use
loopback fixtures only. It is the executable form of the F-3 specification for Codex to port or replace.

Contract
  deadline_get(host, target, headers, stop_mono_ns, ...) -> Result | raises Refused/DeadlineExceeded/TransportFailure
  * Every blocking step (DNS, connect, TLS handshake, send, each recv) is bounded by stop_mono_ns - now.
  * At most ONE resolver worker may be outstanding process-wide; a stalled resolver is abandoned (daemon thread)
    and any new request is refused (resolver_busy) until it exits, so stalls cannot accumulate threads.
  * Exactly one attempt; no retry, redirect, keep-alive or decompression. Connection: close is sent.
  * HTTP/1.1, status 200 only, body framed by Content-Length XOR chunked; header block <= 16 KiB; body <= max_bytes.
  * Completion (last body byte parsed) must be strictly before stop_mono_ns, else DeadlineExceeded("complete").
  * Socket is always closed (finally). No bytes are parsed after the deadline.
"""
import hashlib
import socket
import ssl
import threading
import time
from dataclasses import dataclass, field

HEADER_CAP = 16 * 1024
NS = 10**9


class Refused(Exception):
    """Pre-I/O refusal (no socket was created)."""


class DeadlineExceeded(Exception):
    def __init__(self, stage):
        super().__init__(stage)
        self.stage = stage


class TransportFailure(Exception):
    def __init__(self, stage, kind):
        super().__init__(f"{stage}:{kind}")
        self.stage, self.kind = stage, kind


@dataclass
class Result:
    status: int
    headers: dict
    body: bytes
    peer: tuple
    tls_leaf_sha256: str
    tls_version: str
    timings: dict = field(default_factory=dict)


# ---------------------------------------------------------------- bounded resolver (single outstanding worker)
_resolver_lock = threading.Lock()
_resolver_thread = None


def resolver_in_flight():
    t = _resolver_thread
    return t is not None and t.is_alive()


def _resolve(host, port, resolver, remaining_s):
    global _resolver_thread
    with _resolver_lock:
        if resolver_in_flight():
            raise TransportFailure("dns", "resolver_busy")
        box = {}

        def work():
            try:
                box["addrs"] = resolver(host, port)
            except Exception as e:                       # noqa: BLE001 - reported as a failure kind
                box["error"] = type(e).__name__

        _resolver_thread = threading.Thread(target=work, name="ofc109-resolver", daemon=True)
        _resolver_thread.start()
        t = _resolver_thread
    t.join(remaining_s)
    if t.is_alive():
        raise DeadlineExceeded("dns")                    # worker abandoned; blocks new requests until it exits
    if "error" in box or not box.get("addrs"):
        raise TransportFailure("dns", box.get("error", "no_address"))
    return box["addrs"]


def system_resolver(host, port):
    return [ai[4][:2] for ai in socket.getaddrinfo(host, port, socket.AF_UNSPEC, socket.SOCK_STREAM)]


# ---------------------------------------------------------------- the request
def deadline_get(host, target, headers, stop_mono_ns, *, port=443, ssl_context=None, resolver=system_resolver,
                 connect_hook=None, max_bytes=64 * 1024, clock=time.monotonic_ns, wall=time.time_ns):
    t = {"start_mono_ns": clock(), "start_utc_ns": wall(), "stop_mono_ns": stop_mono_ns}

    def left(stage):
        r = stop_mono_ns - clock()
        if r <= 0:
            raise DeadlineExceeded(stage)
        return r / NS

    if stop_mono_ns <= t["start_mono_ns"]:
        raise Refused("no remaining authorization budget")
    if not target.startswith("/") or any(c in target for c in "\r\n ") or any(
            "\r" in k + v or "\n" in k + v for k, v in headers.items()):
        raise Refused("malformed request")
    addrs = _resolve(host, port, resolver, left("dns"))
    t["resolved_mono_ns"] = clock()
    sock = None
    try:
        last = None
        for addr in addrs:
            try:
                if connect_hook:
                    connect_hook(addr, left("connect"))
                sock = socket.create_connection(addr, timeout=left("connect"))
                break
            except DeadlineExceeded:
                raise
            except socket.timeout:
                raise DeadlineExceeded("connect") from None
            except OSError as e:
                last = type(e).__name__
                if stop_mono_ns - clock() <= 0:
                    raise DeadlineExceeded("connect") from None
        if sock is None:
            raise TransportFailure("connect", last or "no_address")
        peer = sock.getpeername()[:2]
        t["connected_mono_ns"] = clock()
        leaf, version = "", "plaintext-test-only"
        if ssl_context is not None:
            sock.settimeout(left("tls"))
            try:
                sock = ssl_context.wrap_socket(sock, server_hostname=host, do_handshake_on_connect=False)
                sock.settimeout(left("tls"))
                sock.do_handshake()
            except socket.timeout:
                raise DeadlineExceeded("tls") from None
            except ssl.SSLCertVerificationError:
                raise TransportFailure("tls", "certificate_verification") from None
            except (ssl.SSLError, OSError) as e:
                if stop_mono_ns - clock() <= 0:
                    raise DeadlineExceeded("tls") from None
                raise TransportFailure("tls", type(e).__name__) from None
            leaf = hashlib.sha256(sock.getpeercert(binary_form=True)).hexdigest()
            version = sock.version()
            t["tls_mono_ns"] = clock()
        req = (f"GET {target} HTTP/1.1\r\nHost: {host}\r\n"
               + "".join(f"{k}: {v}\r\n" for k, v in headers.items())
               + "Accept-Encoding: identity\r\nConnection: close\r\n\r\n").encode("ascii")
        sock.settimeout(left("send"))
        try:
            sock.sendall(req)
        except socket.timeout:
            raise DeadlineExceeded("send") from None
        except OSError as e:
            raise TransportFailure("send", type(e).__name__) from None
        t["sent_mono_ns"] = clock()
        reader = _Reader(sock, left)
        head = reader.until(b"\r\n\r\n", HEADER_CAP, "headers")
        t["headers_mono_ns"] = clock()
        status, hdrs = _parse_head(head)
        if status != 200:
            raise TransportFailure("status", str(status))
        if hdrs.get("content-encoding", "identity").lower() != "identity":
            raise TransportFailure("framing", "content-encoding")
        te, cl = hdrs.get("transfer-encoding"), hdrs.get("content-length")
        if (te is None) == (cl is None) or (te is not None and te.lower() != "chunked"):
            raise TransportFailure("framing", "need exactly one of content-length or chunked")
        if cl is not None:
            if not cl.isdigit() or int(cl) > max_bytes:
                raise TransportFailure("framing", "content-length")
            body = reader.exact(int(cl), "body")
        else:
            body = _chunked(reader, max_bytes)
        t["received_mono_ns"], t["received_utc_ns"] = clock(), wall()
        if t["received_mono_ns"] >= stop_mono_ns:
            raise DeadlineExceeded("complete")
        return Result(status, hdrs, body, peer, leaf, version, t)
    finally:
        if sock is not None:
            try:
                sock.close()
            except OSError:
                pass


class _Reader:
    def __init__(self, sock, left):
        self.sock, self.left, self.buf = sock, left, b""

    def _fill(self, stage):
        self.sock.settimeout(self.left(stage))
        try:
            chunk = self.sock.recv(4096)
        except socket.timeout:
            raise DeadlineExceeded(stage) from None
        except OSError as e:
            raise TransportFailure(stage, type(e).__name__) from None
        if not chunk:
            raise TransportFailure(stage, "incomplete")
        self.buf += chunk

    def until(self, marker, cap, stage):
        while marker not in self.buf:
            if len(self.buf) > cap:
                raise TransportFailure(stage, "too_large")
            self._fill(stage)
        i = self.buf.index(marker)
        out, self.buf = self.buf[:i], self.buf[i + len(marker):]
        if len(out) > cap:
            raise TransportFailure(stage, "too_large")
        return out

    def exact(self, n, stage):
        while len(self.buf) < n:
            self._fill(stage)
        out, self.buf = self.buf[:n], self.buf[n:]
        return out


def _parse_head(head):
    try:
        lines = head.decode("iso-8859-1").split("\r\n")
        proto, code = lines[0].split(" ", 2)[:2]
        if proto != "HTTP/1.1" or not code.isdigit():
            raise ValueError
        hdrs = {}
        for line in lines[1:]:
            k, v = line.split(":", 1)
            k = k.strip().lower()
            if not k or any(c in k for c in " \t"):
                raise ValueError
            if k in hdrs:
                if k in ("content-length", "transfer-encoding", "content-encoding"):
                    raise ValueError                     # ambiguous framing/encoding: refuse
                continue                                 # other repeats (e.g. Vary): first value kept
            hdrs[k] = v.strip()
        return int(code), hdrs
    except ValueError:
        raise TransportFailure("headers", "malformed") from None


def _chunked(reader, max_bytes):
    body = b""
    while True:
        size_line = reader.until(b"\r\n", 64, "body").split(b";")[0]
        try:
            n = int(size_line, 16)
        except ValueError:
            raise TransportFailure("body", "chunk_size") from None
        if n == 0:
            reader.until(b"\r\n", HEADER_CAP, "body")    # no trailers expected; terminating CRLF
            return body
        if len(body) + n > max_bytes:
            raise TransportFailure("body", "too_large")
        body += reader.exact(n, "body")
        if reader.exact(2, "body") != b"\r\n":
            raise TransportFailure("body", "chunk_framing")
