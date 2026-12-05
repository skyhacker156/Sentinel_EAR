"""OFC-109 synthetic fault-injection fixtures (Claude; AUTHOR-GENERATED). Loopback (127.0.0.1) only.

A scripted TLS server per test: each behaviour controls when the TCP accept, the TLS handshake, the header bytes
and the body bytes happen. Certificates are generated per run with the system `openssl` binary into a private
temporary directory: a CA-signed leaf for paper-api.alpaca.markets and one for a wrong host. The client trusts
only the fixture CA. No external network address is ever used: the resolver is injected and returns 127.0.0.1.
"""
import os
import socket
import ssl
import subprocess
import tempfile
import threading
import time

HOST = "paper-api.alpaca.markets"
ASSET = (b'{"class":"crypto","fractionable":true,"min_order_size":"0.000022733",'
         b'"min_trade_increment":"0.000000001","price_increment":"0.000000001",'
         b'"status":"active","symbol":"BTC/USD","tradable":true}')


def make_pki():
    d = tempfile.mkdtemp(prefix="ofc109-pki-")
    run = lambda *a: subprocess.run(a, cwd=d, check=True, capture_output=True)  # noqa: E731
    run("openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "2", "-subj", "/CN=ofc109-test-ca",
        "-addext", "basicConstraints=critical,CA:TRUE", "-addext", "keyUsage=critical,keyCertSign,cRLSign",
        "-keyout", "ca.key", "-out", "ca.pem")
    for name, cn in (("good", HOST), ("wrong", "wrong-host.invalid")):
        run("openssl", "req", "-newkey", "rsa:2048", "-nodes", "-subj", f"/CN={cn}", "-keyout", f"{name}.key",
            "-out", f"{name}.csr")
        with open(os.path.join(d, f"{name}.ext"), "w") as f:
            f.write(f"subjectAltName=DNS:{cn}\nbasicConstraints=CA:FALSE\nkeyUsage=critical,digitalSignature,"
                    "keyEncipherment\nextendedKeyUsage=serverAuth\nsubjectKeyIdentifier=hash\n"
                    "authorityKeyIdentifier=keyid,issuer\n")
        run("openssl", "x509", "-req", "-in", f"{name}.csr", "-CA", "ca.pem", "-CAkey", "ca.key", "-CAcreateserial",
            "-days", "2", "-out", f"{name}.pem", "-extfile", f"{name}.ext")
    return d


def client_context(pki):
    ctx = ssl.create_default_context(cafile=os.path.join(pki, "ca.pem"))
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    return ctx


def response(body=ASSET, status="200 OK", extra=b"", framing="length"):
    head = f"HTTP/1.1 {status}\r\nContent-Type: application/json\r\nDate: Sat, 05 Dec 2026 05:00:00 GMT\r\n" \
           f"X-Request-ID: fixture-0001\r\n".encode() + extra
    if framing == "length":
        return head + f"Content-Length: {len(body)}\r\n\r\n".encode() + body
    if framing == "chunked":
        mid = len(body) // 2
        chunks = b"".join(f"{len(c):x}\r\n".encode() + c + b"\r\n" for c in (body[:mid], body[mid:]))
        return head + b"Transfer-Encoding: chunked\r\n\r\n" + chunks + b"0\r\n\r\n"
    return head + b"\r\n" + body                                      # no framing


class Server:
    """behaviour(conn_raw, wrap) runs in a thread per accepted connection. wrap() performs the TLS handshake."""

    def __init__(self, pki, behaviour, cert="good"):
        self.ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        self.ctx.load_cert_chain(os.path.join(pki, f"{cert}.pem"), os.path.join(pki, f"{cert}.key"))
        self.sock = socket.socket()
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen(8)
        self.port = self.sock.getsockname()[1]
        self.behaviour, self.accepts, self.stop = behaviour, 0, False
        threading.Thread(target=self._loop, daemon=True).start()

    def _loop(self):
        self.sock.settimeout(0.2)
        while not self.stop:
            try:
                c, _ = self.sock.accept()
            except (socket.timeout, OSError):
                continue
            self.accepts += 1
            threading.Thread(target=self._one, args=(c,), daemon=True).start()

    def _one(self, c):
        wrapped = []

        def wrap():
            wrapped.append(self.ctx.wrap_socket(c, server_side=True))
            return wrapped[-1]
        try:
            self.behaviour(c, wrap)
        except Exception:                                 # noqa: BLE001 - client aborts are expected
            pass
        finally:
            for s in wrapped + [c]:
                try:
                    s.close()
                except OSError:
                    pass

    def resolver(self):
        return lambda host, port: [("127.0.0.1", self.port)]

    def close(self):
        self.stop = True
        self.sock.close()


def drain_request(t):
    t.settimeout(5)
    buf = b""
    while b"\r\n\r\n" not in buf:
        d = t.recv(4096)
        if not d:
            return buf
        buf += d
    return buf


# ------------------------------------------------------------------ behaviours
def ok(payload=None, delay=0.0):
    def b(c, wrap):
        t = wrap(); drain_request(t); time.sleep(delay); t.sendall(payload or response())
        time.sleep(0.05)
    return b


def tls_delay(seconds):
    def b(c, wrap):
        time.sleep(seconds); t = wrap(); drain_request(t); t.sendall(response())
    return b


def header_drip(interval):
    def b(c, wrap):
        t = wrap(); drain_request(t)
        for byte in response():
            t.sendall(bytes([byte])); time.sleep(interval)
    return b


def body_drip(interval):
    def b(c, wrap):
        t = wrap(); drain_request(t); r = response(); i = r.index(b"\r\n\r\n") + 4
        t.sendall(r[:i])
        for byte in r[i:]:
            t.sendall(bytes([byte])); time.sleep(interval)
    return b


def truncated(framing="length"):
    def b(c, wrap):
        t = wrap(); drain_request(t); r = response(framing=framing); t.sendall(r[: len(r) - 20])
    return b


def silent_after_request():
    def b(c, wrap):
        t = wrap(); drain_request(t); time.sleep(10)
    return b


def no_tls_handshake():
    def b(c, wrap):
        time.sleep(10)
    return b


class DripRelay:
    """TCP relay in front of a Server that forwards server->client bytes one at a time (TLS handshake drip)."""

    def __init__(self, upstream_port, interval):
        self.sock = socket.socket(); self.sock.bind(("127.0.0.1", 0)); self.sock.listen(4)
        self.port, self.up, self.interval, self.stop = self.sock.getsockname()[1], upstream_port, interval, False
        threading.Thread(target=self._loop, daemon=True).start()

    def _loop(self):
        self.sock.settimeout(0.2)
        while not self.stop:
            try:
                c, _ = self.sock.accept()
            except (socket.timeout, OSError):
                continue
            u = socket.create_connection(("127.0.0.1", self.up))
            threading.Thread(target=self._pipe, args=(c, u, 0), daemon=True).start()
            threading.Thread(target=self._pipe, args=(u, c, self.interval), daemon=True).start()

    def _pipe(self, a, b, interval):
        try:
            while True:
                d = a.recv(4096)
                if not d:
                    break
                if interval:
                    for byte in d:
                        b.sendall(bytes([byte])); time.sleep(interval)
                else:
                    b.sendall(d)
        except OSError:
            pass
        finally:
            for s in (a, b):
                try:
                    s.close()
                except OSError:
                    pass

    def resolver(self):
        return lambda host, port: [("127.0.0.1", self.port)]

    def close(self):
        self.stop = True
        self.sock.close()
