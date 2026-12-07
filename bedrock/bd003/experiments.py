"""BD-003-PRE isolated experiments against 076ad7e: monkeypatches only, nothing production. Same PYTHONPATH as test_bd002. Args: parity | x"""
import sys, json, unittest
from fractions import Fraction as F
import test_bd002 as B, test_session_rt04 as W, test_p21_paper as T
from sl_pt_001i import p21_paper as PP, reality as R
mode=sys.argv.pop(1)
if mode=='parity':
    PP.P21PaperEngine.realized=property(lambda s:[(int(r["body"]["t_ns"]),F(r["body"]["pnl"])) for r in s.journal.records if r["type"]=="ROUND_CLOSED"],lambda s,v:None)
    s=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromModule(B),unittest.defaultTestLoader.loadTestsFromTestCase(W.RT04)])
    s.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(T.Paper)); 
    r=unittest.TextTestRunner(verbosity=0).run(s); print('parity',r.testsRun,len(r.failures),len(r.errors))
else:
    T.setUpModule()
    for side in('sell','buy'):
        t=B.Harness('test_H2_H3_H7_native_exit'); t.setUp(); t.lag(side,4); o,sent=t.go()
        print(side,'lag one comparison ->',o['classification'],[x['side'] for x in sent],'venue btc',float(t.venue.btc),[b['status'] for b in t.points()][-4:])
        try: t.execute('stepf'); print('restart ok')
        except SystemExit as e: print('restart:',e)
    # in-memory vs durable timestamps / sums now
    t=B.Harness('test_H2_H3_H7_native_exit'); t.setUp(); t.venue.sell_short=F('0.02'); eng=[]
    real=PP.P21PaperEngine.__init__
    def init(s,*a,**k): real(s,*a,**k); eng.append(s)
    PP.P21PaperEngine.__init__=init; t.go(); e=eng[-1]
    print('live',[str(x[1]) for x in e.realized],'durable',[r['body']['pnl'] for r in e.journal.records if r['type']=='ROUND_CLOSED'])
    # scan of a whole RT04 -> RT04X journal by from_journal
    import test_rt04x as Y
    y=Y.RT04X('test_flat'); y.setUp(); y.x(); J=y.J()
    for name,rs in(('whole',J),('from last flat baseline',J[max(i for i,r in enumerate(J) if r['type']=='P21_BASELINE' and F(r['body']['btc'])==0):])):
        try: R.from_journal(rs); print(name,'ok')
        except ValueError as x: print(name,'raises',x)
