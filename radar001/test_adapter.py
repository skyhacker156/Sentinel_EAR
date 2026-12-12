"""C2 isolated fixtures. No credentials, broker I/O or order method."""
import contextlib
import io
import hashlib
import json
import socket
import tempfile
import unittest
from dataclasses import replace
from fractions import Fraction as F
from itertools import count
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch

from radar001 import terminal as t
from sl_pt_001i import p21, p21_paper as pp, paper_pair, live_market, d11r_f3
from sl_pt_001i.f3_fixture import AssetReplay
from sl_pt_001i.broker import BrokerReadError

NOW = 1796083261000000000
ETH = 'ETH/USD'
ID = '10000000-1234-4000-8000-000000000001'


class Adapter(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(socket.socket,'connect',side_effect=AssertionError('offline')))
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        snapshot = json.loads(t.DEMO.read_text())
        self.asset = snapshot['assets'][1]
        self.asset.update(id=ID,fractionable=True)
        self.raw = json.dumps(self.asset).encode()
        self.pol = p21.freeze('3000.04','3000.04',self.raw,symbol=ETH,asset_id=ID)
        self.rec = dict(symbol=ETH,asset_id=ID,policy_digest=self.pol.digest(),max_buy_reservation_usd='15')
        self.panel = t.Panel(self.root,F('.10'))
        picks = t.shortlist(t.Feed(t.demo()),snapshot,F('.10'),paper=True)
        self.assertEqual([p['instrument'] for p in picks],[ETH])
        self.panel.select(picks[0])
        self.broker = pp.AlpacaPaperBroker(NS(),symbol=ETH,asset_id=ID)

    def test_policy(self):
        self.panel.check_release(self.pol,self.rec)
        self.assertEqual(pp.policy_from_fields(self.pol.fields()),self.pol)
        self.assertEqual(self.pol.max_buy_reservation,15)
        self.assertGreaterEqual(self.pol.equity_buy_gate,2700)
        for changes in [dict(symbol='BTC/USD'),dict(id=ID[:-1]+'2'),dict(price_increment='0.1'),
                        dict(min_order_size='1'),dict(min_trade_increment='1'),dict(tradable=False)]:
            with self.assertRaises(ValueError):
                p21.normalize_asset(json.dumps(dict(self.asset,**changes)),self.pol)

    def test_preflight_release(self):
        d=d11r_f3
        doc=dict.fromkeys(d.RELEASE_KEYS,'fixture')
        doc.update(gate=d.GATE,scope=d.SCOPE,issued_utc='2026-12-12T10:00:00Z',
                   candidate_commit='a'*40,symbol=ETH,asset_id=ID)
        path=self.root/'release'
        path.write_text(json.dumps(doc))
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        self.assertEqual(d.check_release(path,digest,lambda:'a'*40,with_pair=True),(digest,ETH,ID))

    def test_d11r_quote(self):
        acct=dict(cash='3000.04',equity='3000.04')
        quote=dict(t='2026-12-01T00:01:01Z',bp=3000,ap=3001,bs=1,**{'as':1})
        def check(sym,now):
            tap=NS(quote_body={'quotes':{sym:quote}})
            return d11r_f3.operative_p21({'data':{'account':acct}},tap,now,self.raw,symbol=ETH,asset_id=ID)
        pol,p=check(ETH,NOW)
        self.assertEqual((pol,p.quote.symbol),(self.pol,ETH))
        with self.assertRaises(d11r_f3.Fail):
            check('BTC/USD',NOW)
        with self.assertRaises(d11r_f3.Fail):
            check(ETH,NOW+16*10**9)

    def test_one_use_scope(self):
        gate,scope=pp.GATES['trip']
        rec=dict(self.rec,gate=gate,scope=scope,candidate_commit='a'*40,experiment_id='FIXTURE',
                 issued_utc='2026-12-01T00:00:00Z',entry_deadline_utc='2026-12-01T00:05:00Z',
                 exit_deadline_utc='2026-12-01T00:25:00Z',expires_utc='2026-12-01T00:25:00Z',
                 d11r_report_sha256='b'*64,predecessor_closure_sha256='c'*64,
                 max_buy_reservation_usd='15.00',entry_limit_headroom_bps='5',
                 session_transition=pp.SESSIONS['trip'],session_end_utc='2026-12-01T00:35:00Z')
        def read(cmd='trip'):
            path=self.root/'record'
            path.write_text(json.dumps(rec))
            return pp.check_release(cmd,path,hashlib.sha256(path.read_bytes()).hexdigest(),lambda:'a'*40,NOW)[0]
        self.panel.check_release(self.pol,read())
        with self.assertRaises(SystemExit):
            read('start')
        rec['max_buy_reservation_usd']='15.01'
        with self.assertRaises(SystemExit):
            read()

    def test_refuse_drift(self):
        for changes in [dict(asset_id=ID[:-1]+'2'),dict(symbol='BTC/USD'),dict(policy_digest='0'*64),
                        dict(max_buy_reservation_usd='16'),dict(symbol='../USD')]:
            with self.assertRaises(ValueError):
                self.panel.check_release(self.pol,dict(self.rec,**changes))
        for change in [dict(qty_increment=F(1)),dict(price_increment=F(1)),dict(f_res=F(0)),dict(equity_buy_gate=2699)]:
            pol=replace(self.pol,**change)
            with self.assertRaises(ValueError):
                self.panel.check_release(pol,dict(self.rec,policy_digest=pol.digest()))

    def test_legacy(self):
        pol=p21.freeze('3000','3000',json.dumps(dict(self.asset,symbol='BTC/USD')))
        self.assertNotIn('asset_id',pol.fields())
        self.assertEqual(pp.policy_from_fields(pol.fields()),pol)
        self.assertEqual(paper_pair.released({}),('BTC/USD',''))
        with self.assertRaises(ValueError):
            self.panel.check_release(pol,{})

    def test_venue(self):
        def get(url):
            self.assertIn('ETH%2FUSD',url)
            bar=dict(t='2026-12-01T00:00:00Z',o=1,h=2,l=1,c=2,v=1,n=1,vw=1)
            quote=dict(t='2026-12-01T00:01:01Z',bp=3000,ap=3001,bs=1,**{'as':1})
            doc=({'quotes':{key:quote}} if 'quotes' in url else {'bars':{key:[bar]},'next_page_token':None})
            return NS(status=200,reason='OK',cls='OK',header_fields=[],raw=json.dumps(doc).encode())
        market=live_market.LiveMarket(NS(get=get),clock=lambda:NOW,symbol=ETH)
        key=ETH
        self.assertEqual(market.quote().symbol,ETH)
        self.assertEqual(market.bar_t(),NOW-61*10**9)
        key='BTC/USD'
        for fn in (market.quote,market.bar_t):
            with self.assertRaises(live_market.MarketDataInvalid):
                fn()

    def test_step_f(self):
        clock=count(NOW).__next__
        mono=count(1000000000).__next__
        replay=AssetReplay(lambda stop:self.raw,clock,mono)
        adapter=pp.PaperSealedAdapter({},lambda headers,stop:replay.get(stop),symbol=ETH)
        market=NS(clock=clock,bar_t=lambda:NOW-61*10**9,quote=lambda:t.life.Quote(F(3000),F(3001),NOW,ETH),symbol=ETH)
        journal=t.Journal(str(self.root/'j'))
        eng=pp.P21PaperEngine(t.Ledger(F('3000.04')),journal,self.broker,self.pol,market,
                adapter=adapter,binding_check=lambda:True,monotonic=mono,scope='stepf',provenance_dir=self.root)
        acct=dict(pp.RAW_TEXT,cash='3000.04',equity='3000.04',_http=200,multiplier='1',
                  **dict.fromkeys(pp.RAW_FALSE,False))
        self.broker.c=NS(get_account=lambda:acct,get_positions=lambda:[],list_open_orders=lambda:[],
                         list_all_orders=lambda **kw:[],_call=lambda *_:[])
        eng.resume_authority()
        release=dict(self.rec,experiment_id='FIXTURE',candidate_commit='a'*40,expires_utc='2026-12-01T00:02:00Z',
                     d11r_report_sha256='c'*64)
        candidate=dict(commit='a'*40,tree='b'*40)
        eng.mark(pp.GATES['stepf'][1],release,'e'*64,dict(candidate_tree=candidate['tree']))
        proposal=eng.check_feasibility('STEP_F',F('3000.04'),F('3000.04'))
        self.assertEqual(proposal.body()['symbol'],ETH)
        self.assertEqual(journal.of_type('P21_METADATA')[0]['body']['observation']['endpoint'],'/v2/assets/ETH%2FUSD')
        self.assertLessEqual(t.plan(proposal,F('.10'),self.pol)['loss'],F('.10'))
        eng.reconcile()
        path=pp.export_renewal(eng,acct,release,'e'*64,candidate,self.root/'renewal')
        self.assertEqual((path.parent/'ETHUSD_asset.raw').read_bytes(),self.raw)
        trip=pp.P21PaperEngine(t.Ledger(F(0)),journal,self.broker,self.pol,market,
                adapter=adapter,binding_check=lambda:True,monotonic=mono,scope='trip',provenance_dir=self.root)
        trip.resume_authority()
        trip.accept_renewal(path.parent,release,candidate,clock())
        trip.mark(pp.GATES['trip'][1],release,'f'*64)
        trip.check_feasibility('PRE_START',acct['cash'],acct['equity'])
        trip.send_released=True
        trip.deadlines={'BUY':NOW+60*10**9}
        trip.max_buy_r=F(15)
        trip.entry_headroom=F(5,10000)
        self.panel.check_release(self.pol,self.rec)
        self.panel.bind(trip,market)
        buy=trip._proposal('BUY')
        self.panel.read=lambda _:buy.approval_token
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(self.panel.confirm(buy),buy.approval_token)
            self.assertIsNone(self.panel.confirm(replace(buy,quote=replace(buy.quote,symbol='BTC/USD'))))
        self.assertFalse(journal.of_type('SEND_INTENT'))

    def test_position(self):
        pos=dict(asset_id=ID,symbol='ETHUSD',asset_class='crypto',side='long',qty='0.004',qty_available='0.004')
        rows=({'cash':'2988'},[pos],[])
        def refusal():
            observed=pp.reality.observe(rows,rows,False,NOW,NOW,symbol=ETH,asset_id=ID)
            return pp.reality.unusable(observed,NOW,10**9)
        self.assertFalse(refusal())
        pos['asset_id']=ID[:-1]+'3'
        self.assertTrue(refusal())
        pos['symbol']='BTCUSD'
        self.assertTrue(refusal())

    def test_maximum(self):
        raw=json.dumps(dict(self.asset,max_order_size='1'))
        pol=p21.freeze('3000.04','3000.04',raw,symbol=ETH,asset_id=ID)
        self.assertEqual(pp.policy_from_fields(pol.fields()),pol)
        with self.assertRaises(ValueError):
            p21.normalize_asset(self.raw,pol)
        with self.assertRaises(ValueError):
            self.panel.check_release(pol,dict(self.rec,policy_digest=pol.digest()))

    def test_before_consumption(self):
        args=['trip','--adopt-policy-digest',self.pol.digest(),'--d11r-report','fixture',
              '--journal-dir','unused','--out','unused','--renewal','unused','--predecessor-closure','unused']
        with patch.object(pp,'check_release',return_value=(dict(self.rec,symbol='BTC/USD'),'x')), \
             patch.object(pp,'adopted_policy',return_value=self.pol), patch.object(pp,'consume_release') as consume:
            with self.assertRaisesRegex(SystemExit,'Release differs'):
                pp.main(args,radar=self.panel)
            consume.assert_not_called()

    def test_fill_identity(self):
        row=dict(_http=200,id='oid',client_order_id='SL1I-test',asset_id=ID,symbol='ETHUSD')
        b=self.broker
        b.c.get_order_by_coid=lambda _:row
        b.c._call=lambda *_:[dict(order_id='oid',symbol=row['symbol'])]
        self.assertEqual(b.get_order_by_coid('SL1I-test')['_http'],200)
        self.assertEqual(b.get_fills()[0]['client_order_id'],'SL1I-test')
        row['symbol']='BTCUSD'
        self.assertIsNone(b.get_order_by_coid('SL1I-test')['_http'])
        with self.assertRaises(BrokerReadError):
            b.get_fills()

    def test_fee_currency(self):
        intent=dict(type='SEND_INTENT',body=dict(coid='c',request=dict(symbol=ETH)))
        evidence=dict(type='OP_FEE_EVIDENCE',body=dict(source='ALPACA_CFEE_GET',mapping='VENUE_LINKED',
                      activity_sha256='0'*64,fill_id='f',asset='ETH',amount='0.001'))
        args=([intent,evidence],[dict(fill_id='f',coid='c')],{'c':'buy'},dict(btc=F('.001'),usd=0))
        self.assertTrue(pp._fee_evidenced(*args))
        evidence['body']['asset']='BTC'
        self.assertFalse(pp._fee_evidenced(*args))
