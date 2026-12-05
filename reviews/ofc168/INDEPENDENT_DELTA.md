# OFC-168 | HOLD before first BUY

Exact clean e77af5eb34dbde823fbb0a0861f3f5b723d3cb75, tree 3e26e9325f59f8eab810a792bddd026563b69c80, parent 0633abdc6826e77fe75696cc4f749745409b3e43. Verified two-file delta. Independently executed C22/22 once plus five new injected scenarios below. Synthetic account and transport only, sockets disabled. No historical regression rerun; author 736 executions/11 mutations remain author evidence. Activation NONE. No founder PowerShell.

**X1 / first entry.** Immediate fee deduction now permits a separately token-approved net SELL in the fixture; full and smaller fees reached observed flat, certified=no. Large deficit and surplus refused; a subminimum partial fill stayed residual. Amount bounds are cumulative by credited asset across the attempt, but do not establish causation or freshness. Repeated unrelated debits of 0.000000100 BTC: first two absorbed as pending, further deficit refused. A consistently understated positions response (100 grid increments low, actual holdings intact) produced a net SELL, real fixture residual 0.000000100 BTC, classification ROUND_TRIP_COMPLETED_FLAT, certified=no. Separately, a 0.000000100 BTC deduction appearing at SELL submission left 0.000112979 BTC held and UNRESOLVED. The fake SELL request was refused; no recovery or top-up. Require independently corroborated sellable quantity, conservative residual classification while attribution/posting is pending, and a bounded manual exit procedure for delayed deductions. A later balance observation alone cannot attribute a fee. If these cannot be established, keep entry held.

**Release/renewal.** Equal-to-expiry at the transport callback (after durable intent) refused with zero fake POSTs. Expiry during the hold still prevented exit with BTC held. Recommend separate finite, explicitly founder-selected BUY and manual risk-reducing EXIT deadlines and a defined terminal residual/escalation disposition. No implicit extension. PRE_START rejected one-cent equity drift. C tested stale renewal, local sequence/head tampering, missing private provenance, one-attempt reuse and existing journal continuity. The actual admission bound is 15 s on the older quote/metadata receipt. H=300 s is a possible founder-approved handoff interval only if D13 explicitly authorizes fresh read-only PRE_START with complete eligibility/reconciliation plus exact policy, quote and asset feasibility; preserve separate Step F, 15 s freshness at proposal/send, and no automatic renewal. It is not adopted. Reader compares candidate commit but does not compare supplied tree to independently expected tree. Pin both and check release/basis, stage/side and all public fields when validating externally.

**Evidence blockers.** Ordinary order/fee/manifest edits now fail. A one-record authentic prefix ending at the D13 marker, with summaries and manifest recomputed, passed even with the complete original local journal supplied: certified NO_ENTRY although that journal contains both filled legs. Fix by determining the expected attempt end independently from the local completed attempt or sealed terminal anchor, requiring a genuine terminal disposition and rejecting incomplete or reordered ranges. A private canary inside an allowed RECONCILE body was exported. Keep raw bodies and full hash chain private; publish field-by-field validated projections and local anchor references. No claim of real secret leakage.

**Fee certification.** Normal filled cases correctly remain uncertified. derive_closure tests membership of fill IDs in OP_FEE_EVIDENCE, not amount, denomination or authenticated source; no operational evidence writer here. Alpaca documents end-of-day posting; its CFEE example has an activity ID, date, symbol, signed quantity and price, with no fill/order identifier. A future separately authorized GET-only read of account activities by type CFEE after posting needs complete coverage and an unambiguous mapping to each attributable fill, including partial fills; require a venue-supported linkage if existing fields cannot establish it. Neither timely posting nor a unique mapping is established for this paper account. No account query performed. [Crypto spot fees](https://docs.alpaca.markets/us/docs/crypto-fees) · [Account activities](https://docs.alpaca.markets/us/docs/account-activities).

**Reproduction.** Python 3.12 -B with the existing OFC-165 guard, isolated environment, candidate harness, tests_i and ofc164 fixture directory on PYTHONPATH. Ran test_p21_paper.py and the following delta.py separately. Outcomes and combined-log SHA-256:

~~~text
39fc91b82a219ae018f398b40fb5d0927b5f818be104823fb17c92e43961e270  ofc168/delta.py.log
eae4555685977f43f8f727c2b315c8db9275b075dc11f9430d3a7465ad26f851  ofc168/test_p21_paper.py.log
stale understated positions: ROUND_TRIP_COMPLETED_FLAT no actual fixture BTC 1/10000000
unrelated repeated 1e-7 debits: {'btc': '0.0000002', 'usd': '0'} ['buy'] UNRESOLVED
fee first appears at SELL submission: ['buy', 'sell'] UNRESOLVED no 112979/1000000000
equality at final transport gate: durable intent, zero submits
field canary exported; re-manifested marker-only prefix accepted against entire real fixture journal as certified NO_ENTRY
~~~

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
    print('unrelated repeated 1e-7 debits:',o['pending_fee_shortfall'],f.sides(),o['classification'])
    assert F(o['pending_fee_shortfall']['btc'])<=F('0.0025')*F(o['bought_btc']) and f.sides()==['buy']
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
    f.release_over={'expires_utc':f.utc(f.clock()+2*t.NS)}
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
    assert b'PRIVATE-FIELD-CANARY' in (out/'attempt_records.jsonl').read_bytes()
    doc=P.verify_closure(out,journal=f.journal().records)
    records=[json.loads(l) for l in (out/'attempt_records.jsonl').read_bytes().splitlines()]
    R=records[:1]
    doc['journal'].update(head_seq=R[0]['seq'],head_hash=R[0]['hash'])
    doc['orders'],doc['events']=P.project_attempt(R)
    doc['outcome']=P.derive_closure(R)
    put(out,P.CLOSURE_FILE,P.jcs_bytes(doc)+b'\n')
    put(out,'attempt_records.jsonl',P.jcs_bytes(R[0])+b'\n')
    o=outcomes(f,out)
    assert (o['classification'],o['certified'])==('NO_ENTRY','yes') and len(f.posts())==2
    print('field canary exported; re-manifested marker-only prefix accepted against entire real fixture journal as certified NO_ENTRY')
finally:
    t.tearDownModule()
~~~
