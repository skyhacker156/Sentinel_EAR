"""Offline tests for live.py. Synthetic frames and a loopback server only. Run: python test_live.py"""
import ast
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import live as L
from websockets.exceptions import ConnectionClosed
from websockets.sync.client import connect
from websockets.sync.server import serve

ACK = json.dumps(dict(result=list(L.STREAMS), id=1))
W0 = 1_800_000_000 * L.NS


def q(s, bid, ask, u, bq='1', aq='1'):
    return json.dumps(dict(stream=f'{s.lower()}@bookTicker', data=dict(u=u, s=s, b=str(bid), B=bq, a=str(ask), A=aq)))


def t(s, px, tid, e, qty='0.5'):
    return json.dumps(dict(stream=f'{s.lower()}@trade', data=dict(e='trade', E=e, s=s, t=tid, p=str(px), q=qty, T=e, m=False, M=True)))


class Clock:
    def __init__(self): self.m = 0
    def mono(self): return self.m
    def wall(self): return W0 + self.m
    def sleep(self, s): self.m += int(s * L.NS)


class Pong:
    def __init__(self, ok): self.ok = ok
    def is_set(self): return self.ok


class Fake:
    """script(seconds since connect, clock) returns a list of frames, or raises."""
    def __init__(self, clock, script, pong=True): self.c, self.script, self.pong, self.q, self.t0, self.closed = clock, script, pong, [ACK], clock.m, False
    def send(self, x): self.sent = x
    def ping(self): return Pong(self.pong)
    def close(self): self.closed = True
    def recv(self, timeout):
        if not self.q:
            self.c.sleep(timeout)
            self.q = list(self.script((self.c.m - self.t0) / L.NS, self.c))
        if not self.q:
            raise TimeoutError
        return self.q.pop(0)


def market():
    k = dict(u=0, t=0)
    def script(sec, c):
        k['u'] += 1
        out = []
        for i, s in enumerate(L.SYMBOLS):
            base = (90000, 3000, 150)[i] * (1 + .0001 * ((k['u'] * (i + 3)) % 17))
            out.append(q(s, round(base, 2), round(base * 1.0002, 2), k['u']))
            if k['u'] % 5 == 0:
                out.append(t(s, round(base, 2), 100 + k['u'] // 5, (W0 + c.m) // 1_000_000 - 40))
        return out
    return script


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root, self.c = Path(self.tmp.name), Clock()

    def go(self, scripts, minutes=60, key=lambda: '', cap=L.MAX_BYTES, pong=True, offset=0.01, name='s'):
        out = self.root / name
        out.mkdir()
        todo = list(scripts)
        def dial():
            x = todo.pop(0) if len(todo) > 1 else todo[0]
            if isinstance(x, BaseException):
                raise x
            return Fake(self.c, x, pong)
        s = L.Session(out, dial, dict(clock_offset_s=offset), minutes=minutes, cap=cap, wall=self.c.wall, mono=self.c.mono, sleep=self.c.sleep, key=key, echo=lambda x: None)
        return s.run(), L.verify(out), out, s


class Whole(Base):
    def test_clean_hour_passes_and_replays(self):
        why, d, out, _ = self.go([market()])
        self.assertEqual((why, d['system_check'], d['minutes_covered'], d['gaps'], d['problems']), ('duration', 'PASS', 60, [], []))
        self.assertEqual(d['summary']['BTCUSD']['trade_ids_skipped'], 0)
        self.assertAlmostEqual(d['summary']['ETHUSD']['spread_bp'], 2, places=1)
        self.assertAlmostEqual(d['summary']['ETHUSD']['taker_round_trip_floor_bp'], 6, places=1)
        self.assertAlmostEqual(d['median_trade_delay_ms'], 40, delta=2)
        self.assertEqual(json.loads((out / 'report.json').read_text())['system_check'], 'PASS')
        self.assertIn('STOPPED: duration', (out / 'live.html').read_text())

    def test_tampering_is_detected(self):
        _, _, out, _ = self.go([market()], minutes=2)
        self.assertFalse(L.verify(out)['checks']['Ran the full 60 minutes'])
        for name, a, b in (('raw.jsonl', b'"b\\": \\"9', b'"b\\": \\"8'), ('normalized.jsonl', b'"bid":"9', b'"bid":"8'), ('ledger.jsonl', b'"trades":', b'"tradeS":')):
            p = out / name
            old = p.read_bytes()
            self.assertTrue(a in old, name)
            p.write_bytes(old.replace(a, b, 1))
            self.assertTrue(L.verify(out)['problems'], name)
            p.write_bytes(old)
        self.assertFalse(L.verify(out)['problems'])

    def test_power_loss_is_reported(self):
        _, _, out, _ = self.go([market()], minutes=2)
        p = out / 'raw.jsonl'
        p.write_bytes(p.read_bytes()[:-30])
        led = (out / 'ledger.jsonl').read_text().splitlines()
        (out / 'ledger.jsonl').write_text('\n'.join(led[:-1]) + '\n')
        d = L.verify(out)
        self.assertEqual(d['system_check'], 'FAIL')
        self.assertTrue(any('no STOP' in x for x in d['problems']) and any('damaged' in x for x in d['problems']))


class Interruptions(Base):
    def cut(self, after):
        m = market()
        def script(sec, c):
            if sec > after:
                raise ConnectionResetError
            return m(sec, c)
        return script

    def test_reconnect_records_gap(self):
        why, d, _, _ = self.go([self.cut(600), market()])
        self.assertEqual((why, len(d['gaps']), d['gaps'][0]['kind'], d['system_check']), ('duration', 1, 'DISCONNECTED', 'PASS'))
        self.assertGreater(d['gaps'][0]['seconds'], .9)

    def test_third_drop_stops(self):
        why, d, _, _ = self.go([self.cut(30)])
        self.assertEqual((why, d['counts']['drops'], d['system_check']), ('too_many_drops', 3, 'FAIL'))

    def test_never_connects(self):
        why, d, _, _ = self.go([TimeoutError()])
        self.assertEqual(why, 'too_many_drops')
        self.assertFalse(d['problems'])

    def test_quiet_but_alive_is_not_a_gap(self):
        m = market()
        why, d, _, _ = self.go([lambda s, c: [] if 100 < s < 200 else m(s, c)])
        self.assertEqual((why, d['gaps'], d['system_check']), ('duration', [], 'PASS'))
        self.assertGreaterEqual(d['counts']['quiet_but_alive'], 2)
        self.assertGreater(d['summary']['BTCUSD']['longest_quote_silence_s'], 95)

    def test_silent_and_dead_is_a_drop(self):
        m = market()
        why, d, _, _ = self.go([lambda s, c: [] if s > 100 else m(s, c)], pong=False)
        self.assertEqual((why, d['gaps'][0]['why']), ('too_many_drops', 'no_reply_to_ping'))

    def test_server_shutdown_reconnects(self):
        why, d, _, _ = self.go([lambda s, c: ['{"e":"serverShutdown","E":1}'], market()])
        self.assertEqual((why, d['gaps'][0]['why']), ('duration', 'server_shutdown'))

    def test_pc_pause_is_recorded_and_not_counted_as_covered(self):
        m, once = market(), []
        def script(s, c):
            if s > 300 and not once:
                once.append(1)
                c.sleep(400)
            return m(s, c)
        why, d, _, _ = self.go([script])
        self.assertEqual((d['gaps'][0]['kind'], d['system_check']), ('LOCAL_STALL', 'FAIL'))
        self.assertLess(d['minutes_covered'], 55)
        self.assertFalse(d['checks']['At least 57 of 60 minutes covered'])

    def test_missing_confirmation_fails_the_check(self):
        m = market()
        with mock.patch(f'{__name__}.ACK', '{"stream":"btcusd@trade","data":{"e":"serverNote","s":"BTCUSD"}}'):
            _, d, _, _ = self.go([m])
        self.assertIsNone(d['problems'] or None)
        self.assertFalse(d['checks']['Server confirmed all six streams by name'])

    def test_refused_by_venue_is_never_retried(self):
        from websockets.exceptions import InvalidStatus
        from websockets.http11 import Response
        from websockets.datastructures import Headers
        for code in (401, 403, 429, 451):
            why, d, _, s = self.go([InvalidStatus(Response(code, 'x', Headers()))], name=str(code))
            self.assertEqual((why, s.drops), (f'http_{code}', 0))


class Limits(Base):
    def test_storage_limit(self):
        why, d, out, s = self.go([market()], cap=L.RESERVE + 200_000)
        self.assertEqual((why, d['problems']), ('storage_limit', []))
        self.assertLess(sum(p.stat().st_size for p in out.iterdir()), L.RESERVE + 200_000)

    def test_founder_quit(self):
        why, d, _, _ = self.go([market()], key=lambda: 'Q' if self.c.m > 90 * L.NS else '')
        self.assertEqual((why, d['problems'], d['system_check']), ('founder_quit', [], 'FAIL'))

    def test_interrupt(self):
        def script(s, c): raise KeyboardInterrupt
        why, d, _, _ = self.go([script])
        self.assertEqual((why, d['problems']), ('founder_interrupt', []))

    def test_clock_behind_exchange(self):
        n = iter(range(1, 10 ** 6))
        why, *_ = self.go([lambda s, c: [t('BTCUSD', 90000, next(n), (W0 + c.m) // 1_000_000 + 2500)]])
        self.assertEqual(why, 'local_clock_behind_exchange')

    def test_wrong_subscription(self):
        why, *_ = self.go([lambda s, c: ['{"result":["btcusd@trade"],"id":1}']])
        self.assertEqual(why, 'subscription_mismatch')

    def test_unknown_clock_or_missing_symbol_fails_the_check(self):
        m = market()
        _, d, _, _ = self.go([lambda s, c: [x for x in m(s, c) if 'SOLUSD' not in x]], offset=None)
        bad = {k for k, v in d['checks'].items() if not v}
        self.assertEqual(bad, {'PC clock within 1 second', 'Quotes received for all three symbols'})


class Figures(unittest.TestCase):
    def feed(self, items):
        st, rows, mins = L.State(), [], []
        for n, (sec, x) in enumerate(items):
            rec = dict(n=n, recv_ns=W0 + int(sec * L.NS), mono_ns=int(sec * L.NS), **({'event': x} if isinstance(x, dict) else {'body': x}))
            r, m = st.feed(rec)
            rows += r
            mins += m
        return st, rows, mins

    def ticks(self, end, extra):
        base = [(i, dict(kind='CONNECTED' if i == 0 else 'TICK')) for i in range(end + 1)]
        return sorted(base + extra, key=lambda z: z[0])

    def test_time_weighting_by_hand(self):
        # Worked by hand: 30 s at bid 100 x 40, ask 101 x 10; then 30 s at 100 x 10, ask 100.5 x 30
        _, _, mins = self.feed(self.ticks(60, [(0.0, q('BTCUSD', 100, 101, 1, '40', '10')), (30.0, q('BTCUSD', 100, 100.5, 2, '10', '30')), (10.5, t('BTCUSD', 100, 1, 1, '2')), (11.5, t('BTCUSD', 101, 4, 1, '1'))]))
        v = mins[0]['symbols']['BTCUSD']
        self.assertAlmostEqual(v['spread_bp'], (1e4 / 100.5 + 5000 / 100.25) / 2, places=4)
        self.assertAlmostEqual(v['imbalance'], (.6 - .5) / 2, places=6)
        self.assertAlmostEqual(v['bid_usd'], (4000 + 1000) / 2)
        self.assertEqual((v['trades'], v['volume_usd'], v['covers_ref_pct']), (2, 301, 0))
        self.assertAlmostEqual(v['displacement_bp'], 1e4 * (100.25 / 100.5 - 1), places=4)
        self.assertAlmostEqual(v['taker_round_trip_floor_bp'], v['spread_bp'] + 4)

    def test_divergence_and_relative_figures(self):
        ex = [(0.0, q('BTCUSD', 100, 101, 1)), (0.0, q('ETHUSD', 100, 101, 1))]
        ex += [(60 * m + 1.5, t('BTCUSD', 100, m + 1, 1, '1' if m < 10 else '3')) for m in range(11)]
        ex += [(630.0, q('ETHUSD', 101, 102, 2)), (630.0, q('BTCUSD', 100.5, 101.5, 2))]
        _, _, mins = self.feed(self.ticks(660, ex))
        self.assertIsNone(mins[9]['symbols']['BTCUSD']['relative_volume'])
        self.assertEqual(mins[10]['symbols']['BTCUSD']['relative_volume'], 3)
        self.assertAlmostEqual(mins[10]['symbols']['ETHUSD']['divergence_from_btc_bp'], 5000 / 100.5, places=4)
        self.assertIsNone(mins[10]['symbols']['ETHUSD']['volatility_expansion'])      # earlier volatility was zero

    def test_bad_messages_are_kept_and_flagged(self):
        st, rows, _ = self.feed(self.ticks(5, [(1.1, q('BTCUSD', 100, 101, 5)), (1.2, q('BTCUSD', 90, 91, 4)), (1.3, q('BTCUSD', 101, 101, 6)), (1.4, q('BTCUSD', 'NaN', 101, 7)),
                                               (1.5, t('BTCUSD', 100, 7, 1)), (1.6, t('BTCUSD', 100, 7, 1)), (1.7, t('BTCUSD', 100, 10, 1)), (1.8, 'not json'), (1.9, '[]'), (2.0, '{"stream":"xrpusd@trade","data":{"s":"XRPUSD"}}')]))
        self.assertEqual([r['flags'] for r in rows], [[], ['OUT_OF_ORDER'], ['LOCKED_OR_CROSSED'], ['INVALID'], [], ['REPEAT'], ['ID_JUMP_2']])
        self.assertEqual((st.count['unparsed'], st.syms['BTCUSD'].missing_trades, st.syms['BTCUSD'].trades), (3, 2, 2))
        self.assertIsNone(rows[0]['event_ms'])

    def test_unexplained_silence(self):
        st, _, _ = self.feed(self.ticks(60, []))
        self.assertEqual(st.count['unexplained_silence'], 1)


class Gate(unittest.TestCase):
    now = datetime(2026, 12, 28, 15, 0, tzinfo=timezone.utc)

    def write(self, **ch):
        d = dict(decision='AUTHORIZE', live_py_sha256=L.code_sha(), scope=L.SCOPE, limits=L.LIMITS, verification_commit='a' * 40, issued_utc='2026-12-28T14:59:00Z', expires_utc='2026-12-28T18:00:00Z')
        d.update(ch)
        p = Path(self.tmp.name) / 'a.txt'
        p.write_text('\r\n'.join([L.GRANT] + [f'{k}: {v}' for k, v in d.items() if v is not None]) + '\r\n', encoding='ascii', newline='')
        return p

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_exact_record_only(self):
        self.assertEqual(L.authorization(self.write(), self.now)[1], 'a' * 40)
        for ch in (dict(decision='DENY'), dict(live_py_sha256='0' * 64), dict(scope='all'), dict(limits='none'), dict(verification_commit='pending'), dict(expires_utc='2026-12-28T14:59:30Z'),
                   dict(expires_utc='2026-12-29T14:59:30Z'), dict(issued_utc='2026-12-28T15:01:00Z'), dict(issued_utc='x'), dict(extra='1'), dict(scope=None)):
            with self.assertRaises(L.Refused, msg=str(ch)):
                L.authorization(self.write(**ch), self.now)

    def test_run_refuses_without_console(self):
        old, sys.stdin = sys.stdin, open(L.__file__)
        try:
            with self.assertRaises(L.Refused):
                L.main(['run', '--root', self.tmp.name])
        finally:
            sys.stdin.close()
            sys.stdin = old

    def test_refuses_repository_folder(self):
        (Path(self.tmp.name) / '.git').mkdir()
        with self.assertRaises(L.Refused):
            L.preflight(Path(self.tmp.name) / 'x')


class ReadOnly(unittest.TestCase):
    def test_one_host_and_no_other_network_path(self):
        src = Path(L.__file__).read_text('utf-8')
        mods = {n.name.split('.')[0] for x in ast.walk(ast.parse(src)) if isinstance(x, ast.Import) for n in x.names} | \
               {x.module.split('.')[0] for x in ast.walk(ast.parse(src)) if isinstance(x, ast.ImportFrom)}
        self.assertFalse(mods & {'socket', 'http', 'urllib', 'requests', 'ssl', 'subprocess', 'ctypes', 'importlib'}, mods)
        self.assertEqual(L.URL, 'wss://stream.binance.us:9443/stream?streams=btcusd@trade/btcusd@bookTicker/ethusd@trade/ethusd@bookTicker/solusd@trade/solusd@bookTicker')
        self.assertEqual(src.count('legacy=True)'), 1)
        self.assertEqual((src.count('wss://'), src.count('.send('), src.count('os.environ')), (1, 1, 0))
        for word in ('APCA', 'apiKey', 'listenKey', 'signature', '/order', 'alpaca'):
            self.assertNotIn(word, src)


class Loopback(Base):
    def test_real_socket(self):
        n = []
        def handler(ws):
            n.append(json.loads(ws.recv())['method'])
            ws.send(ACK)
            first = len(n) == 1
            for u in range(1, 8 if first else 10 ** 6):
                try:
                    for s in L.SYMBOLS:
                        ws.send(q(s, 100, 100.1, u + 1000 * len(n)))
                    ws.send(t('BTCUSD', 100, u + 1000 * len(n), time.time_ns() // 1_000_000))
                except ConnectionClosed:
                    return
                time.sleep(.05)
        with serve(handler, '127.0.0.1', 0) as srv:
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            port = srv.socket.getsockname()[1]
            out = self.root / 'loop'
            out.mkdir()
            s = L.Session(out, lambda: connect(f'ws://127.0.0.1:{port}/', proxy=None, close_timeout=1, legacy=True), dict(clock_offset_s=0.0), minutes=.07, echo=lambda x: None)
            why = s.run()
            srv.shutdown()
        d = L.verify(out)
        self.assertEqual((why, n[:2], d['problems'], d['counts']['drops']), ('duration', ['LIST_SUBSCRIPTIONS'] * 2, [], 1))
        self.assertGreater(d['summary']['BTCUSD']['trades'], 20)
        self.assertGreater(d['summary']['BTCUSD']['trade_ids_skipped'], 900)


if __name__ == '__main__':
    unittest.main()
