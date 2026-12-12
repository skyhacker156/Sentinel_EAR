import contextlib
import io
import json
import socket
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from radar001 import terminal as t
from sl_pt_001i import p21_paper


def approve(prompt):
    return prompt.split(' to confirm')[0][5:]


class Terminal(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.enterContext(patch.object(socket.socket,'connect',side_effect=AssertionError('offline only')))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        self.feed = t.Feed(t.demo())
        self.picks = self.feed.screen()
        self.feed.focus = t.BTC
        self.panel = t.Panel(self.folder,t.budget('.10'),approve,lambda:'S',lambda s:None)
        self.broker = t.StubBroker(3000,fee_rate=t.FEE)

    def trip(self):
        return t.simulate(self.feed,self.panel,self.broker)

    def test_discretionary(self):
        result=self.trip()
        self.assertEqual(result['milestone'],'ROUND_TRIP_COMPLETED')
        self.assertEqual(self.broker.btc,0)
        self.assertEqual(len(self.broker.orders),2)
        self.assertEqual(self.panel.reason,'discretionary')
        plan=self.panel.levels
        self.assertLessEqual(plan['reserved'],15)
        self.assertLessEqual(plan['loss'],t.F('.10'))
        self.assertAlmostEqual(float(plan['breakeven_pct']),40,6)
        self.assertEqual(3000-self.broker.cash,plan['friction'])
        self.assertEqual(len(t.Journal(self.folder/'orders.jsonl').of_type('TERMINAL')),2)

    def test_no_auto_exit(self):
        self.panel.poll=lambda:'Q'
        self.trip()
        self.assertEqual(len(self.broker.orders),1)
        self.assertGreater(self.broker.btc,0)

    def test_declined_sell_requires_new_request(self):
        calls=[]
        def read(prompt):
            calls.append(prompt)
            return '' if len(calls)==2 else approve(prompt)
        self.panel.read=read
        self.trip()
        self.assertEqual(len(calls),3)
        self.assertEqual(len(self.broker.orders),2)

    def test_entry_declined(self):
        self.panel.read=lambda _: 'yes'
        self.trip()
        self.assertFalse(self.broker.orders)

    def test_outstanding_order_blocks_exit(self):
        def poll():
            self.broker.list_open_orders=lambda:[dict(side='sell')]
            return 'S'
        self.panel.poll=poll
        self.trip()
        self.assertEqual(len(self.broker.orders),1)

    def test_stale_during_confirmation(self):
        def delay(prompt):
            self.feed.now+=6
            return approve(prompt)
        self.panel.read=delay
        self.trip()
        self.assertFalse(self.broker.orders)

    def test_risk_too_small(self):
        self.panel.risk=t.F('.01')
        self.trip()
        self.assertFalse(self.broker.orders)

    def test_exit_floor(self):
        self.panel.risk=t.F('1')
        self.trip()
        self.assertFalse(self.broker.orders)

    def test_account_floor(self):
        self.broker.cash=t.F(2699)
        self.trip()
        self.assertFalse(self.broker.orders)

    def test_replay(self):
        path=self.folder/'raw.jsonl'
        with path.open('w') as f:
            for ts,msg in t.demo():
                print(json.dumps(dict(received=t.bb.utc(ts),body=json.dumps(msg))),file=f)
        self.assertEqual(t.Feed(t.recording(path)).screen(),self.picks)
        self.assertEqual(len(self.picks),5)
        self.assertEqual(self.picks[0]['symbol'],t.BTC)
        none=t.Feed((ts,m) for ts,m in t.demo() if not isinstance(m,dict) or m['type']!='ticker')
        self.assertEqual(none.screen(),[])

    def test_symbol(self):
        self.feed.focus='ETH-USD'
        with self.assertRaises(ValueError):
            self.trip()

    def test_levels(self):
        levels=dict(target=110,stop=90)
        self.assertEqual(t.crossing(90,levels),'stop-triggered')
        self.assertEqual(t.crossing(110,levels),'target-triggered')

    def test_release_gate(self):
        args=['--adopt-policy-digest','x','--d11r-report','x','--journal-dir','x','--out','x']
        with self.assertRaisesRegex(SystemExit,'no FD-TRIP release'):
            p21_paper.main(['trip',*args],radar=self.panel)
        with self.assertRaisesRegex(SystemExit,'manual trip'):
            p21_paper.main(['start',*args],radar=self.panel)

    def test_early_profit(self):
        keys=iter(['']*7+['S'])
        self.panel.poll=lambda:next(keys)
        self.trip()
        self.assertEqual(self.panel.reason,'discretionary')
        self.assertGreater(self.broker.cash,3000)

    def test_target_still_needs_s(self):
        keys=iter(['']*20+['S'])
        self.panel.poll=lambda:next(keys)
        self.trip()
        self.assertEqual(self.panel.reason,'target-triggered')
        self.assertEqual(len(self.broker.orders),2)

    def test_no_auto_at_target(self):
        keys=iter(['']*21+['Q'])
        self.panel.poll=lambda:next(keys)
        self.trip()
        self.assertEqual(len(self.broker.orders),1)

    def test_partial_exit_not_repeated(self):
        def poll():
            self.broker.default=('partial',t.F(1,2))
            return 'S'
        self.panel.poll=poll
        self.trip()
        self.assertEqual(len(self.broker.orders),2)
        self.assertGreater(self.broker.btc,0)

    def test_unresolved_balance(self):
        self.broker.other_positions=[dict(symbol='ETHUSD',asset_class='crypto',qty='1')]
        try:
            self.trip()
        except t.life.GovernanceRefusal:
            pass
        self.assertFalse(self.broker.orders)
