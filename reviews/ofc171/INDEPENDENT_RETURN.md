# OFC-171 | HOLD before first entry

Independent review of f08bc400a229f3b386060375ccc414a5e97eb853, tree 0503636059c5917dae1a3a8329a529af0c417b81, parent e77af5eb34dbde823fbb0a0861f3f5b723d3cb75. Clean checkout. Two changed files: p21_paper.py and its ofc164 test module. Synthetic, isolated verification only. No private founder data, credentials, broker traffic or orders.

## First-entry prerequisites

1. **FD-C-6 corroboration remains open.** With position responses consistently understated by 0.000000100 BTC, the fixture retained exactly that amount after EXIT. The successor correctly returned EXITED_PENDING_ATTRIBUTION, certified=no. It still sizes from the single positions view. Gross FILL/order data, repeated positions reads, a same-source zero, and a venue rejection cannot independently establish net sellable BTC. Two unrelated 0.000000100 BTC debits were accepted cumulatively as pending before a further unexplained debit exceeded the bound and stopped the exit. No fee was inferred. The displayed possible maximum is the recorded discrepancy under the assumed flow of funds, not a bound on arbitrary stale balances, hidden holdings or external adjustments. Label that condition in the evidence. Required next evidence: an account-applicable, timely, independently sourced net-quantity or attributable debit usable *before exit*, with source, denomination, timing and linkage established. Check retained authorized records or written venue support for those properties. The existing flat D11R snapshot cannot establish post-fill inventory; another identical GET cannot establish independence. If the venue cannot provide it, the adopted requirement blocks entry unless the founder explicitly amends policy. Acknowledging risk does not satisfy the current gate.
2. **FD-C-5 PRE_START eligibility is incomplete.** Ran an eligible Step F, then changed only trading_blocked to true in every account response. The unchanged bound account still produced two fake submits, including the BUY. This demonstrates a missing client gate independently of how the real venue would respond. verify_renewal validates the *old* eligibility snapshot; execute reads a fresh account but passes only cash/equity to check_feasibility. Reuse the adopted eligibility predicates on the fresh PRE_START account and fail before any proposal/intent. Cover blocked, inactive and malformed responses without refreezing. Account/root binding and open-order reconciliation remain in the inherited invocation; they do not check this flag.

## Corrections verified offline

- Delayed 0.000000100 BTC deduction at first SELL: terminal rejection, second smaller EXIT with fresh typed approval and distinct COID, net zero at fake venue, EXITED_PENDING_ATTRIBUTION and uncertified. Unresolved intents/ambiguity refused further proposals. The entry limit is one; later manual exits share the 10-proposal cap; no automatic submission or top-up.
- FD-C-4 requires absolute deadlines at issuance +300 s for entry and +1500 s for exit. At exact expiry after intent and before fake transmission, BUY and EXIT separately refused. The in-window EXIT can proceed after entry authority ends. Outside exit authority, the remaining position is reported for founder disposition.
- FD-C-5 accepted handoff at 300 s and refused at 301 s from the older of quote timestamp and metadata receipt. PRE_START independently obtains quote/asset inputs and reproduces the policy, with one-cent equity drift refused. Separate Step F, per-order 15 s freshness and the commit/tree/experiment/policy/D11R/stage/side context remain in force. Missing provenance, wrong context and replay negatives passed.
- Authentic marker-only closure prefix with regenerated manifest refused against local terminal anchor. Closure now requires the local hash chain and full range to the unique END. Canary in an allowed RECONCILE body stayed private. Output contains projections rather than the private range. No claim that these controls alone authenticate a privately rewritten journal.

## Certification limitations

- **Closure basis still editable:** changed only d11r_report_sha256 to 64 zeros and regenerated the closure manifest. verify_closure accepted against the unmodified local journal. Bind the exact D11R hash into the attempt marker or independently resolve it from the verified renewal and check it in the reader. This affects evidence acceptance, independently of order transmission.
- Every actual filled closure remains uncertified on this pin. The reader requires per-fill amounts, credited denominations, source and mapping labels, digest shape and matching totals. It has no CFEE evidence writer or authenticated raw-record/mapping verification. A label and well-formed digest cannot establish that a private CFEE record really maps to that fill. Pending-attribution classification also prevents certification. A later separately authorized post-posting read and verifiable unambiguous mapping/reconciliation are needed for FD-C-3 closure. No fee amount or account-specific venue behavior established here. This downstream limitation alone does not demonstrate that a manually approved exit is impossible.

Founder PowerShell NONE; Activation NONE. D15R, Step F and D13 remain separately gated. No production edits. Author mutations were not repeated.

Independent final-pin suite once: 415 intraday, 214 legacy, 7 N1/N3, 3 N2, parity 16+12, G6, GPT3, A21, B17, C28 = 742 overlapping executions. Stage return codes all zero. Additional adversarial controls ran on the same pin. First custom EXIT assertion expected the literal "D13" while the journal correctly recorded "FD-C-4 exit deadline passed". Corrected the diagnostic expectation and reran only that EXIT boundary with a one-second clock advance; it passed. The initial control log is retained in the fingerprint list. Python 3.12 -B, isolated HOME, non-loopback connections/DNS guarded; operational controls used FakeAlpaca with sockets disabled. For reproduction, run the two scripts below with harness, harness/tests_i, and the ofc164 test directory on PYTHONPATH, plus the OFC-165 offline guard.
~~~
3c0b1505901076a29b87b935d0127fa3c5713ee6097831bbb5b42148e7a89147  A.log
f79e4d721f15b02cfb2777222da4e7d3d7e059de871173aa5592465214c344a7  B.log
5819c4fdf1d29fba817c5445b3f4e458bb8b6edc723670c3d2c7af9e812e8756  C.log
b45cbb440fe08cb440a1baa3af38f7bc8d0bce62313eef02c0e7ec1856866c63  G.log
1e3963e5e0bee542cda2530c380c2954ef8df9e38c5d4a36db00152ff96c971f  delta.log
b505496222364a1ca0f3d0f9551b653126d751ff07eefcbfebc9e9b9b592f745  eligibility.log
63c217e34bc2eb1982c4c4a54c6d76963bc345280ec19776bc409e64e21626d4  exit_only.log
331a9c9f8f91cc111d5c65888fc6ecbd5cd4142e709c9d18c7199b5f7b533187  intraday.log
840da88206abf903811813fd82db637733c9ee7dad99c03bf1cc8f83d415640a  legacy.log
3e5917dfc1786bd7a112da89dae00c8042e7da2032f142c53166e98151766c7c  n1n3.log
cfc7851b5d90660f0258aeda9d17972c22630e4f149d502785f8e47e50af3cf3  n2.log
70fbcc87029bbe292150333b02e81338474305b580dea76436f528bdcdad12ea  parity.log
3fc285fee867f15fe22b0f819eb01fd895d699c1848927638763c0a84d2bcb05  probe.log
~~~

### delta.py

~~~python
from fractions import Fraction as F
from unittest.mock import patch
import json
import test_p21_paper as t
P=t.PP
def case():
    f=t.Corrections(); f.setUp(); return f
def put(folder,name,data):
    (folder/name).write_bytes(data)
    m=folder/P.SUMS
    m.write_text(''.join((P.sha256_hex(data)+'  '+name if l.endswith('  '+name) else l)+'\n' for l in m.read_text().splitlines()))
def outcomes(f,out):
    return P.verify_closure(out,journal=f.journal().records)['outcome']
t.setUpModule()
try:
    f=case()
    original=f.venue.handle
    # Simulate a stale venue view: under-report this attempt's BTC by 100 sats-of-grid (1e-7 BTC).
    def understated(method,target,body):
        status,d=original(method,target,body)
        if target=='/v2/positions' and d:
            n=max(F(0),F(d[0]['qty'])-F('0.000000100'))
            d=[dict(d[0],qty=f.venue._dec(n))] if n else []
        return status,d
    f.venue.handle=understated
    out=f.trade(); o=outcomes(f,out)
    assert f.sides()==['buy','sell'] and f.venue.btc==F('0.000000100')
    print('stale understated positions:',o['classification'],o['certified'],'actual fixture BTC',f.venue.btc)
    f=case()
    orig=f.venue.handle
    count=[0]
    def repeated(method,target,body):
        if target=='/v2/positions' and f.venue.btc and count[0]<4:
            f.venue.btc-=F('0.000000100');count[0]+=1
        return orig(method,target,body)
    f.venue.handle=repeated
    o=outcomes(f,f.trade())
    print('unrelated repeated 1e-7 debits:',o['unattributed_shortfall'],f.sides(),o['classification'])
    assert F(o['unattributed_shortfall']['btc'])<=F('0.0025')*F(o['bought_btc']) and f.sides()==['buy']
    f=case()
    orig=f.venue._submit
    def delayed(body):
        if body['side']=='sell' and len(f.posts())==2:
            f.venue.btc-=F('0.000000100')
        return orig(body)
    f.venue._submit=delayed
    o=outcomes(f,f.trade())
    print('fee first appears at SELL submission:',f.sides(),o['classification'],o['certified'],f.venue.btc)
    f=case()
    r=f.stepf()
    f.release_over={'entry_deadline_utc':f.utc(f.clock()+2*t.NS)}
    orig=t.PP.AlpacaPaperBroker.submit_order
    def at_boundary(self,body,send_gate=None):
        f.clock.sleep(2)
        return orig(self,body,send_gate=send_gate)
    with patch.object(t.PP.AlpacaPaperBroker,'submit_order',at_boundary):
        _,out=f.execute('run',r/P.RENEWAL_FILE,r)
    assert len(f.journal().of_type('SEND_INTENT'))==1 and len(f.journal().of_type('SEND_GATE_REFUSED'))==1 and not f.posts()
    print('equality at final transport gate: durable intent, zero submits')
    f=case()
    orig=t.Journal.append
    def tagged(self,kind,body):
        if kind=='RECONCILE': body=dict(body,private_fixture='PRIVATE-FIELD-CANARY')
        return orig(self,kind,body)
    with patch.object(t.Journal,'append',tagged): out=f.trade()
    assert all(b'PRIVATE-FIELD-CANARY' not in p.read_bytes() for p in out.iterdir())
    J=f.journal().records
    doc=P.verify_closure(out,journal=J)
    start=doc['journal']['anchor_seq']
    R=J[start:start+1]
    doc['journal'].update(end_seq=start,end_hash=R[0]['hash'])
    doc['orders'],doc['events']=P.project_attempt(R)
    doc['outcome']=P.derive_closure(R)
    put(out,P.CLOSURE_FILE,P.jcs_bytes(doc)+b'\n')
    try:P.verify_closure(out,journal=J)
    except ValueError as e: print('prefix refused:',e)
    else:raise AssertionError()
    f=case(); out=f.trade()
    f.remanifest(out,P.CLOSURE_FILE,lambda d:d.update(d11r_report_sha256='0'*64))
    assert outcomes(f,out)
    print('re-manifested D11R basis accepted against local journal')
    for age in (300,301):
        f=case(); r=f.stepf()
        doc=json.loads((r/P.RENEWAL_FILE).read_bytes())
        oldest=min(int(doc['quote']['t_ns']),int(doc['observation']['received_utc_ns']))
        f.clock.t=oldest+age*t.NS
        try:f.execute('run',r/P.RENEWAL_FILE,r)
        except ValueError as e:
            assert age==301 and 'stale' in str(e)
        else:assert age==300 and f.posts()
        print('handoff',age,'POST count',len(f.posts()))
    f=case(); r=f.stepf()
    begin=f.clock()
    f.release_over={'entry_deadline_utc':f.utc(begin+10*t.NS),'exit_deadline_utc':f.utc(begin+156*t.NS)}
    orig=t.PP.AlpacaPaperBroker.submit_order
    def exit_equal(self,body,send_gate=None):
        if body['side']=='sell': f.clock.t=begin+156*t.NS
        return orig(self,body,send_gate=send_gate)
    with patch.object(t.PP.AlpacaPaperBroker,'submit_order',exit_equal):
        _,out=f.execute('run',r/P.RENEWAL_FILE,r)
    assert f.sides()==['buy'] and any('FD-C-4 exit deadline passed' in str(x) for x in f.journal().of_type('SEND_GATE_REFUSED'))
    print('exit at exact callback deadline refused; held',f.venue.btc)
finally:
    t.tearDownModule()
~~~

### eligibility.py

~~~python
import test_p21_paper as t
t.setUpModule()
try:
 f=t.Paper();f.setUp();r=f.stepf()
 orig=f.venue.handle
 def changed(method,target,body):
    st,d=orig(method,target,body)
    if target=='/v2/account': d['trading_blocked']=True
    return st,d
 f.venue.handle=changed
 try: f.execute('run',r/t.PP.RENEWAL_FILE,r)
 except (SystemExit,ValueError) as e: print('refusal',e)
 print('synthetic submit requests after eligibility loss',len(f.posts()))
finally:t.tearDownModule()
~~~
