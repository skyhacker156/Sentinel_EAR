"""Codex's open condition from f9a6ead: on websockets 17.4, the collector's own dial() sends no periodic pings.
Local connection on this PC only (127.0.0.1). About 55 seconds. Run: py -3.12 -B ping_check.py"""
import logging
from pathlib import Path
import sys
import threading
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'sentinel-live-intelligence-001-c'))
import live as L
import websockets
from websockets.sync.client import connect
from websockets.sync.server import serve

SECONDS = 50            # the library's default interval is 20 s
assert websockets.__version__ == '17.4', websockets.__version__


class Pings(logging.Handler):
    """Counts PING frames as the server receives them."""
    n = 0
    def emit(self, record):
        self.n += '< PING' in record.getMessage()


def server():
    log, count = logging.Logger('server', logging.DEBUG), Pings()
    log.addHandler(count)
    s = serve(lambda ws: [None for _ in ws], '127.0.0.1', 0, ping_interval=None, logger=log)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s, count, f'ws://127.0.0.1:{s.socket.getsockname()[1]}/'


ours, ours_n, url = server()
control, control_n, control_url = server()
L.URL = url
a = L.dial(5)
b = connect(control_url, proxy=None, legacy=True)      # the library's defaults: this one must ping, or the count proves nothing
time.sleep(SECONDS)
silent, noisy = ours_n.n, control_n.n
a.ping().wait(5)                                       # one deliberate ping shows our counter works too
time.sleep(.5)
seen = ours_n.n - silent
a.close(), b.close(), ours.shutdown(), control.shutdown()
ok = silent == 0 and noisy >= 2 and seen == 1
print(f'websockets {websockets.__version__}, {SECONDS} s: collector pings {silent}, library-default pings {noisy}, deliberate ping seen {seen} -> {"PASS" if ok else "FAIL"}')
sys.exit(0 if ok else 1)
