"""RADAR-LITE-001 offline tests. No network: WebSocket, Coinbase inventory, Alpaca quotes and account reads injected."""
import io
from unittest.mock import patch
import json
import sys
import tempfile
import time
import unittest
from datetime import datetime, timedelta, timezone
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'harness'))
from sl_pt_001i import lifecycle as life
from radar001 import lite
from radar001.feed import Feed, demo

ASSETS = json.loads((Path(__file__).with_name('demo.json')).read_text(encoding='utf-8'))['assets']
PRICES = {'BTC/USD': 50000, 'ETH/USD': 3000, 'SOL/USD': 150, 'ADA/USD': 1, 'DOGE/USD': F('0.1'), 'LINK/USD': 20}


def quotes(spread_bp=4, age_s=0.5, symbol_override=None, fail=()):
    def q(sym):
        if sym in fail:
            raise ConnectionError('unsupported')
        p = F(PRICES.get(sym, 40))
        h = p * spread_bp / 20000
        return life.Quote(p - h, p + h, time.time_ns() - int(age_s * 1e9), symbol_override or sym)
    return q


def run_demo(tmp, quote_fn, risk='0.10', **kw):
    feed = Feed(demo())
    run = lite.Run(Path(tmp), F(risk), lite.advisory_policies(ASSETS), quote_fn, echo=lambda *a: None, **kw)
    feed.advance(20)
    return run, run.refresh(feed)


class Lite(unittest.TestCase):
    def test_advisory_ignores_account_state_and_discloses_position(self):
        pol = lite.advisory_policies(ASSETS, planning_cash=F(100))       # below governed gate: still screens
        self.assertIn('ETH-USD', pol)
        with tempfile.TemporaryDirectory() as t:
            acct = lambda: ({'cash': '2988.07', 'equity': '3000.04'},
                            [dict(symbol='LTC/USD', qty='0.29925', qty_available='0.29925', avg_entry_price='39.8837')])
            run, d = run_demo(t, quotes(), account_fn=acct)
            self.assertTrue(d['candidates'])
            self.assertEqual(d['positions'][0]['classification'], 'EXTERNAL_UNGOVERNED (FD-LTC-EXT-1)')
            self.assertIn('est_pnl_vs_entry', d['positions'][0])

    def test_position_not_assumed_open(self):
        with tempfile.TemporaryDirectory() as t:
            run, d = run_demo(t, quotes(), account_fn=lambda: ({'cash': '3000', 'equity': '3000'}, []))
            self.assertEqual(d['positions'], [])

    def test_alpaca_repricing_plan_and_labels(self):
        with tempfile.TemporaryDirectory() as t:
            run, d = run_demo(t, quotes(spread_bp=20))
            c = d['candidates'][0]
            self.assertEqual(set(c['plan']), {'entry_limit', 'quantity', 'notional', 'intended_loss', 'stop', 'target',
                                              'gain_at_target', 'est_costs', 'breakeven_win_rate_pct', 'fee_bp_per_side'})
            self.assertGreater(c['alpaca']['spread_ratio'], 3)
            self.assertTrue(any('Alpaca spread' in x for x in c['counterarguments']))
            self.assertIsNone(d['labels']['validated_probability'])
            self.assertIn('HEURISTIC', d['labels']['ranking'])
            latest = json.loads((Path(t) / 'latest.json').read_text())
            self.assertEqual(latest['n'], 1)
            self.assertLessEqual(len(d['candidates']), 5)

    def test_refuses_stale_mismatched_unsupported(self):
        with tempfile.TemporaryDirectory() as t:
            for qf, why in ((quotes(age_s=30), 'stale'), (quotes(symbol_override='XXX/USD'), 'venue identity'),
                            (quotes(fail=set(PRICES)), 'unavailable')):
                run, d = run_demo(t, qf)
                self.assertEqual(d['candidates'], [])
                self.assertTrue(d['refused'] and all(why in r['why'] for r in d['refused']), d['refused'])

    def test_friction_refusal(self):
        with tempfile.TemporaryDirectory() as t:
            run, d = run_demo(t, quotes(spread_bp=400), risk='0.05')
            self.assertEqual(d['candidates'], [])
            self.assertTrue(d['refused'])

    def test_replay_never_proposes(self):
        with tempfile.TemporaryDirectory() as t:
            feed = Feed(demo())
            run = lite.Run(Path(t), F('0.5'), lite.advisory_policies(ASSETS), quotes(), live=False, echo=lambda *a: None)
            feed.advance(20)
            d = run.refresh(feed)
            self.assertEqual(d['candidates'], [])
            self.assertTrue(all('replay' in r['why'] for r in d['refused']))

    def test_levels_and_quit_and_focus(self):
        keys = iter(['1', 'Q'])
        with tempfile.TemporaryDirectory() as t:
            run, d = run_demo(t, quotes(), manual=lite.parse_positions(['ETH/USD:0.004:3000']),
                              levels=lite.parse_levels(['ETH/USD:stop=2990:target=3010']), poll=lambda: next(keys, ''))
            self.assertIn(d['positions'][0]['state'], ('discretionary', 'stop-triggered', 'target-triggered'))
            self.assertFalse(run.wait(Feed(demo()), 5, d['candidates']))
            self.assertEqual(run.focus, d['candidates'][0]['symbol'])

    def test_authorization_records(self):
        pin = 'a' * 40
        now = datetime.now(timezone.utc)
        grant = 'FD-RECON-STANDING'
        fields = dict(lite.GRANTS[grant], decision='AUTHORIZE', candidate_commit=pin,
                      issued_utc=now.isoformat(), expires_utc=(now + timedelta(hours=1)).isoformat())
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / 'fd.txt'
            def write(f):
                p.write_text(grant + '\n' + '\n'.join(f'{k}: {v}' for k,v in f.items()))
            write(fields)
            self.assertEqual(len(lite.authorization(p, grant, now, pin=pin)), 64)
            for bad in (dict(decision='DENY'), dict(candidate_commit='b'*40), dict(scope='none'),
                        dict(expires_utc=now.isoformat()), dict(limits='unlimited')):
                write(dict(fields, **bad))
                with self.assertRaises(lite.Refused):
                    lite.authorization(p, grant, now, pin=pin)
            with self.assertRaises(lite.Refused):
                lite.authorization(None, grant, now, pin=pin)

    def test_live_source_bounded_and_raw_replayable(self):
        frames = [json.dumps(m) for _, m in list(demo())[1:400]]

        class WS:
            def __init__(s): s.sent, s.i = [], 0
            def __enter__(s): return s
            def __exit__(s, *a): pass
            def send(s, m): s.sent.append(json.loads(m))
            def recv(s, timeout=None):
                s.i += 1
                return frames[s.i - 1]
        ws = WS()

        class Pub:
            def __init__(s, raw): s.raw = raw
            def get(s, path):
                return [dict(id=x, status='online', quote_currency='USD') for x in ('ETH-USD', 'ZZZ-USD')], None, 'ok'
        with tempfile.TemporaryDirectory() as t:
            src = lite.live_source(Path(t), 1, {'ETH-USD'}, connect=lambda *a, **k: ws, public=Pub)
            ts, inv = next(src)
            self.assertEqual([p['id'] for p in inv], ['ETH-USD'])       # only Alpaca-tradable pairs subscribed
            for _ in range(50):
                next(src)
            self.assertEqual(ws.sent[0]['product_ids'], ['ETH-USD'])
            self.assertEqual(set(ws.sent[0]['channels']), {'matches', 'heartbeat', 'ticker'})
            src.close()
            lines = (Path(t) / 'raw.jsonl').read_text().splitlines()
            self.assertEqual(len(lines), 50)
            self.assertIn('received', json.loads(lines[0]))
            with self.assertRaises(lite.Refused):
                next(lite.live_source(Path(t) / 'x', 0, {'ETH-USD'}, connect=lambda *a, **k: ws, public=Pub))

    def test_main_demo_end_to_end_and_no_order_modules(self):
        with tempfile.TemporaryDirectory() as t:
            opened = []
            keys = iter([''] * 30 + ['Q'])
            rc = lite.main(['--demo', '--risk', '0.10', '--refresh', '10', '--out', t], quote_fn=quotes(),
                           opener=opened.append, poll=lambda: next(keys, 'Q'))
            self.assertEqual(rc, 0)
            run_dir = next(Path(t).iterdir())
            kinds = [json.loads(x)['kind'] for x in (run_dir / 'lite.jsonl').read_text().splitlines()]
            self.assertEqual(kinds[-1], 'RADAR_LITE_STOP')
            self.assertGreaterEqual(kinds.count('RADAR_LITE_REFRESH'), 2)
            import subprocess
            r = subprocess.run([sys.executable, '-I', '-c', 'import sys; sys.path[:0]=[sys.argv[1], sys.argv[1]+"/harness"]; '
                                'import radar001.lite; print(sorted(m for m in sys.modules if "order" in m or "p21_paper" in m))',
                                str(Path(__file__).resolve().parents[1])], capture_output=True, text=True)
            self.assertEqual(r.stdout.strip(), '[]', r.stderr)
            src = Path(lite.__file__).read_text()
            for banned in ('order_transport', 'paper_broker', 'submit_order', '/v2/orders', '"POST"', 'AlpacaPaperBroker'):
                self.assertNotIn(banned, src)

    def test_live_requires_recon_authorization(self):
        with tempfile.TemporaryDirectory() as t:
            self.assertEqual(2, lite.main(['--live', '--risk', '0.1', '--assets', str(Path(__file__).with_name('demo.json')),
                           '--out', t, '--no-open'], poll=lambda: 'Q'))

    def test_c1_shared_inventory_and_frame_cap(self):
        with tempfile.TemporaryDirectory() as t, patch.object(lite, 'MAX_BYTES', 100):
            class Pub:
                def __init__(self, raw): self.raw = raw
                def get(self, path):
                    self.raw.write(b'x' * 101)
            with self.assertRaises(lite.SessionStop):
                next(lite.live_source(Path(t), 1, {'ETH-USD'}, public=Pub, connect=lambda *a, **k: None))
            self.assertEqual((Path(t)/'raw.jsonl').stat().st_size, 0)

    def test_c1_expired_session_and_zero_wait_poll(self):
        session = lite.Session(1, lambda: '')
        session.expiries.append(datetime.now(timezone.utc) - timedelta(seconds=1))
        with self.assertRaises(lite.SessionStop):
            session.call(lambda: self.fail('expired GET ran'))
        with tempfile.TemporaryDirectory() as t:
            run = lite.Run(Path(t), F('.1'), {}, quotes(), poll=lambda: 'Q')
            self.assertFalse(run.wait(Feed(demo()), 0, []))

    def test_c1_receipt_and_publication_freshness(self):
        with tempfile.TemporaryDirectory() as t:
            clock = [time.time_ns()]
            def quote(sym):
                clock[0] += 2 * life.NS
                p = F(PRICES.get(sym, 40))
                return life.Quote(p*F('0.9998'), p*F('1.0002'), clock[0]-life.NS, sym)
            feed = Feed(demo())
            feed.advance(20)
            run = lite.Run(Path(t), F('.1'), lite.advisory_policies(ASSETS), quote, echo=lambda *a: None)
            doc = run.refresh(feed, now_ns=lambda: clock[0])
            self.assertTrue(doc['candidates'])
            self.assertTrue(any('stale at publication' in r['why'] for r in doc['refused']))
            self.assertTrue(all(0 <= c['alpaca']['age_s'] <= 5 for c in doc['candidates']))

    def test_c1_demo_live_read_refuses_before_get(self):
        with tempfile.TemporaryDirectory() as t, patch.object(lite, 'http_get') as get:
            rc = lite.main(['--demo', '--live-read', '--risk', '.1', '--out', t])
            self.assertEqual(rc, 2)
            get.assert_not_called()
            latest = json.loads((next(Path(t).iterdir())/'latest.json').read_text())
            self.assertEqual(latest['kind'], 'RADAR_LITE_STOP')


if __name__ == '__main__':
    unittest.main()
