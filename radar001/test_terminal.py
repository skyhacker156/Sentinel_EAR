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
        self.snapshot = json.loads(t.DEMO.read_text())
        self.picks = t.shortlist(self.feed,self.snapshot,t.F('.10'))
        self.feed.focus = t.BTC
        self.panel = t.Panel(self.folder,t.budget('.10'),approve,lambda:'S',lambda s:None)
        self.panel.select(self.picks[0])
        self.broker = t.StubBroker(3000,fee_rate=t.FEE)

    def trip(self):
        return t.simulate(self.feed,self.panel,self.broker,snapshot=self.snapshot)

    def test_discretionary(self):
        result=self.trip()
        self.assertEqual(result['milestone'],'ROUND_TRIP_COMPLETED')
        self.assertEqual(self.broker.btc,0)
        self.assertEqual(len(self.broker.orders),2)
        self.assertEqual(self.panel.reason,'discretionary')
        plan=self.panel.levels
        self.assertLessEqual(plan['reserved'],15)
        self.assertLessEqual(plan['loss'],t.F('.10'))
        self.assertEqual(plan['breakeven_pct'],100*plan['loss']/(plan['loss']+plan['gain']))
        self.assertAlmostEqual(float(plan['breakeven_pct']),40,2)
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
        self.assertEqual(t.shortlist(t.Feed(t.demo()),self.snapshot,t.F('.01')),[])
        self.assertFalse(self.broker.orders)

    def test_exit_floor(self):
        self.assertEqual(t.shortlist(t.Feed(t.demo()),self.snapshot,t.F('1')),[])
        self.assertFalse(self.broker.orders)

    def test_account_floor(self):
        self.snapshot['account'].update(cash='2699',equity='2699')
        with self.assertRaises(ValueError):
            self.trip()
        self.assertFalse(self.broker.orders)

    def test_replay(self):
        path=self.folder/'raw.jsonl'
        with path.open('w') as f:
            for ts,msg in t.demo():
                print(json.dumps(dict(received=t.bb.utc(ts),body=json.dumps(msg))),file=f)
        self.assertEqual(t.shortlist(t.Feed(t.recording(path)),self.snapshot,self.panel.risk),self.picks)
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

    def test_all_slots(self):
        tokens=set()
        for pick in self.picks:
            with self.subTest(sym=pick['instrument']), tempfile.TemporaryDirectory() as tmp:
                f=t.Feed(t.demo())
                t.shortlist(f,self.snapshot,self.panel.risk)
                f.focus=pick['symbol']
                panel=t.Panel(Path(tmp),self.panel.risk,approve,lambda:'S',lambda s:None)
                panel.select(pick)
                result=t.simulate(f,panel,snapshot=self.snapshot)
                self.assertEqual(result['milestone'],'ROUND_TRIP_COMPLETED')
                orders=list(panel.eng.broker.orders.values())
                self.assertEqual([o['symbol'] for o in orders],[pick['instrument']]*2)
                self.assertEqual([o['side'] for o in orders],['buy','sell'])
                self.assertEqual(t.F(orders[0]['qty']),t.F(pick['quantity']))
                self.assertLessEqual(t.F(pick['reservation']),15)
                self.assertEqual(panel.eng.ledger.held_btc,0)
                self.assertEqual(panel.reason,'discretionary')
                tokens.add(pick['proposal'][:12])
        self.assertEqual(len(tokens),5)

    def test_broker_account_intersection_before_top_five(self):
        self.snapshot['eligible_symbols'].remove('BTC/USD')
        self.snapshot['assets'][1]['tradable']=False
        self.snapshot['assets'][2]['limit_ioc']=False
        self.snapshot['assets'][3]['min_order_size']='1000'
        del self.snapshot['assets'][4]['price_increment']
        picks=t.shortlist(t.Feed(t.demo()),self.snapshot,self.panel.risk)
        self.assertEqual([r['instrument'] for r in picks],['LINK/USD'])
        self.assertEqual(t.shortlist(t.Feed(t.demo()),self.snapshot,self.panel.risk,paper=True),[])

    def test_account_hold(self):
        for key,value in [('resolved',False),('trading_blocked',True),('equity_floor','3200')]:
            snapshot=json.loads(t.DEMO.read_text())
            snapshot['account'][key]=value
            with self.assertRaises(ValueError):
                t.inventory(snapshot)
        for key in ['open_orders','positions']:
            with self.assertRaises(ValueError):
                t.inventory(dict(self.snapshot,**{key:[{'symbol':'ETH/USD'}]}))

    def test_changed_constraints(self):
        self.snapshot['assets'][0]['price_increment']='0.001'
        with self.assertRaises(ValueError):
            self.trip()
        self.assertFalse(self.broker.orders)

    def test_swapped_quote(self):
        def switch(prompt):
            self.feed.quotes[t.BTC]=self.feed.quotes['ETH-USD']
            return approve(prompt)
        self.panel.read=switch
        self.trip()
        self.assertFalse(self.broker.orders)

    def test_wrong_token(self):
        self.panel.read=lambda _: 'APPROVE '+self.picks[1]['proposal'][:12]
        self.trip()
        self.assertFalse(self.broker.orders)

    def test_foreign_venue_forbidden(self):
        from dataclasses import replace
        policy=replace(t.inventory(self.snapshot)[1]['ETH-USD'],symbol='ETH/USD')
        class Other(t.StubBroker):
            pass
        with self.assertRaises(t.life.GovernanceRefusal):
            t.life.Engine(t.Ledger(3000),t.Journal(self.folder/'foreign'),Other(3000),
                          policy,self.feed.clock,self.feed.bar_t)

    def test_same_price_different_identity(self):
        from dataclasses import replace
        policy=t.inventory(self.snapshot)[1][t.BTC]
        q=self.feed.quote()
        def proposal(sym):
            return t.life.propose_entry('OPERATIONAL_TEST',replace(q,symbol=sym),0,0,3000,
                                        replace(policy,symbol=sym))
        self.assertNotEqual(proposal('BTC/USD').approval_token,proposal('ETH/USD').approval_token)

    def test_wrong_exit_symbol(self):
        def switch(prompt):
            if 'confirm SELL' in prompt:
                self.feed.focus='ETH-USD'
            return approve(prompt)
        self.panel.read=switch
        self.panel.poll=iter(['S','Q']).__next__
        self.trip()
        self.assertEqual(len(self.broker.orders),1)

    def test_markout_all_slots(self):
        self.assertFalse(self.feed.marks)
        self.feed.advance(15)
        t.markouts(self.feed,self.panel,self.picks)
        marks=[json.loads(x) for x in (self.folder/'session.jsonl').read_text().splitlines()][1:]
        self.assertEqual(len(marks),5)
        self.assertEqual(sum(m['selected'] for m in marks),1)
        self.assertTrue(all(m['quote_ns']==20*t.life.NS for m in marks))
        self.assertGreater(marks[0]['net_bp'],0)
        self.assertLess(marks[-1]['net_bp'],0)

    def test_missing_horizon(self):
        feed=t.Feed((ts,m) for ts,m in t.demo() if ts<15)
        picks=t.shortlist(feed,self.snapshot,self.panel.risk)
        t.markouts(feed,self.panel,picks)
        marks=[json.loads(x) for x in (self.folder/'session.jsonl').read_text().splitlines()][1:]
        self.assertEqual(len(marks),5)
        self.assertTrue(all(m['net_bp'] is None for m in marks))

    def test_maximum_and_duplicate(self):
        self.snapshot['assets'][0]['max_order_size']='0.00001'
        picks=t.shortlist(t.Feed(t.demo()),self.snapshot,self.panel.risk)
        self.assertNotIn(t.BTC,[row['symbol'] for row in picks])
        self.snapshot['assets'].append(self.snapshot['assets'][1])
        with self.assertRaises(ValueError):
            t.inventory(self.snapshot)

    def test_send_quote_swapped_after_approval(self):
        from dataclasses import replace
        pol=t.inventory(self.snapshot)[1][t.BTC]
        eng=t.life.Engine(t.Ledger(3000),t.Journal(self.folder/'guard'),self.broker,
                          pol,self.feed.clock,self.feed.bar_t)
        eng.resume_authority()
        q=self.feed.quote()
        p=t.life.propose_entry('OPERATIONAL_TEST',q,self.feed.bar_t(),self.feed.clock(),3000,pol)
        eng.record_proposal(p)
        auth=eng.approve(p,p.approval_token)
        with self.assertRaises(t.life.GovernanceRefusal):
            eng.execute(p,auth,lambda:replace(q,symbol='ETH/USD'))
        self.assertFalse(eng.journal.of_type('SEND_INTENT'))
        self.assertFalse(self.broker.orders)
