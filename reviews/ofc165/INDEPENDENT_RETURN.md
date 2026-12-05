# OFC-165 independent return | HOLD before first entry

Activation NONE. Founder PowerShell NONE. No operational release. Exact clean candidate 0633abdc6826e77fe75696cc4f749745409b3e43, tree 31b9e2f9ccd079aea18d3bdc148ab6a732a3f4ee, parent 4c31ef258852038fa964e46b740381f8bae40f13. Only synthetic tests. No real credentials, broker traffic, orders or recovery.

**X1 — first-entry blocker reproduced.** At the normal operational execute/run boundary, let FakeAlpaca report its gross BUY fill of 0.000113079 BTC, then deduct 0.000000100 BTC from its position. One injected BUY, zero SELL; venue held 0.000112979 BTC. Closure recorded gross holdings of 0.000113079, no successful post-fill reconciliation, INVENTORY_UNRESOLVED and UNRESOLVED. No LEDGER_HALT row was needed for exit to fail. Even with no simulated deduction, two fully filled simulated legs produced ROUND_TRIP_COMPLETED_FLAT with certified=no. The paper adapter supplies zero ledger fee fields and the operational engine labels every actual fill unverified. This candidate cannot furnish the mandatory affirmative fee evidence for a filled, certified FD-C-3 closure. The simulation establishes the failure mode, not the fee treatment of this account.

Minimum correction: link attributable venue evidence of the actual fee, denomination, gross fill and resulting net inventory; reconcile exactly before sizing a manually approved risk-reducing exit. If fees can arrive later, distinguish pending fee certification from eligibility for that exit using independently established sellable inventory. Keep conflicting/unattributed quantities unresolved; never guess fees, sell the gross amount by assumption, top up or invoke recovery. Require a deterministic full/partial fee-deducted case and a post-fill closure that upgrades only on evidenced fees. If no trustworthy fee source exists, return that dependency to the founder before entry. An independently injected subminimum partial fill correctly remained RESIDUAL with 0.000001 BTC and one BUY only.

**Release deadline — first-entry blocker.** check_release validates the manually trusted record and exact digest at startup; a per-domain exclusive marker consumes it before credential loading. Exact candidate, command/scope, experiment syntax and adopted report/policy checks exist. Root/account binding uses the registry and authenticated account in paper_invocation. The release expiry is not carried to the final submission gate. Independently admitted a valid one-second synthetic D13 release, delayed manual approval two seconds, and observed fake BUY at +2 s and SELL at +141 s. Proposal-token expiry is a separate check. Define and enforce the founder's entry/send deadline, including a final transport-boundary check, and specify an explicit risk-reducing exit authority if exposure outlasts the release. Never strand inventory by indiscriminately expiring exits.

**FD-C-3 evidence integrity and privacy — acceptance blockers.** Keeping the original journal untouched, removing both orders and replacing the policy digest with zeros in the closure, then regenerating the manifest, passed verify_closure. It checks only listed orders and does not independently bind all required fields. export_closure copied the whole private journal, including a synthetic pre-D13 private canary, into the export. No inference that a real credential was present. Keep the journal local. Verify exact order/event coverage, approved terms, fill/fee evidence, reconciliation/open orders, provenance, candidate, release, renewal and policy against independently anchored local records. Export only the necessary allowlisted projection. Require positive fee evidence for each fill (absence of an UNVERIFIED row is insufficient).

**FD-C-2 evidence linkage — acceptance blocker.** Changed Step F metadata sequence to 999999 and head hash to zeros; the standalone reader with genuine fixture provenance accepted the re-manifested artifact. D13 did reject these modified bytes through its private report receipt. Removing the private provenance file caused the pair check to fail. The reader needs to compare referenced sequence, observation, timing and head to the actual registered journal and verify expected candidate, experiment, policy and D11R basis. Missing evidence must fail before release to a consumer. A different experiment was rejected. The same untouched renewal was accepted twice with distinct injected same-experiment D13 releases and both entries declined; the D13 record itself remains byte-one-use. Bind each intended attempt to its exact renewal and journal range. experiment_start selects the first historical D13 marker; without explicit attempt boundaries later same-experiment closures can mix runs.

**X2 — conditional prerequisite.** Original 3000/3000 synthetic account and registered-root continuity can proceed. One-cent equity-only change at Step F refused on exact adopted fields. Cash/equity change also refused; C-suite separately verifies cash drift after Step F stops D13. Cash alone need not alter every policy field. No evidence here of the founder's current private-root balances. Compare at the separately released read-only boundary. Preserve D2R digest; report mismatch for founder disposition.

**X3 — separate founder decision.** 1800 seconds is an author proposal. A 16-second-old renewal admitted D13 in the control. Actual quote/metadata freshness at proposal/send is checked separately, and startup resumes/reconciles; accept_renewal checks ledger cash/flat and elapsed time, without a fresh full PRE_START feasibility call or exact current equity comparison. Recommend using the existing 15-second quote/metadata limit as the conservative maximum age at D13 admission, measured from verified evidence times incl. quote, unless the founder adopts a distinct, justified handoff interval with fresh read-only checks at START including current equity, eligibility and independent provenance linkage. Assess manual handoff feasibility before release. No automatic renewal. The separate Step F record remains required.

**Preserved controls.** Smoke and Step F get GET-only brokers; only D13 constructs an order-capable broker in main. Fixture constructors retain exact-type StubBroker/replay admission and the old operational fixture entrypoint still refuses real broker types. The changed seams are class-level broker/provenance/label selection in trusted code; the two test allowlists add only p21_paper.py. No user-selectable subclass exposed in the reviewed CLI. The ledger fsyncs SEND_INTENT before submit; per-proposal manual token/freshness checks remain. C suite covered declined entry, no second filled entry, ambiguous submission without retry, stale renewal, and legacy journal continuity. These are offline results.

**Evidence.** Python 3.12, isolated HOME, no credential environment, external DNS/connect guarded, loopback for existing transport regressions only. New C suite and independent operational controls used deterministic injected transports and socket creation disabled. Ran the existing final-pin command set once (same stage commands as OFC-140 with corrected B17 plus test_p21_paper.py). The following independent control programs use the candidate harness, harness/tests_i and ofc164 test module on PYTHONPATH. Reproduction and log fingerprints follow. Author mutation counts were not independently rerun.

Independent final-pin suite: intraday 415, legacy 214, N1/N3 7, N2 3, parity 16+12, G 6, GPT probe 3, A 21, B 17, C 11. All 725 overlapping executions passed. Seven additional challenge tests and two boundary scenarios ran separately. A challenge PASS can mean a defect reproduced.

~~~text
f83782d8e176135782f5d2969293c0ae14ff2322e32e15baabcb8917d07b2dd8  A.log
b1c113119935c29484525bfaa73c7b744cb42f9a4c2cc0ae3211a2a7bf598a7b  B.log
0986db0df1fca760270661131b959dd757a683afd778db74c39d20c8494d0779  G.log
2287eaf2983c85215a715c90c2c8d52da23629fbedf11a592878cb3c3e0ac68d  boundary.log
c9bf1d38ffe46c154ffba408c13a3faec8744742138854134e0bd905a213cc15  control.py.log
88374f9a13c4d2ca2956f4d5c3137a04508179996633cedd6ce1e7c0893bcc83  intraday.log
291d8a9ae490adc84f83e5a757bdfe902879625c49b6497b5c3f63d4b10e04ed  legacy.log
aeb8eab8eeb87c97d150804b54d470279b25d480780ccf79e9464381ccfc401a  n1n3.log
f2a2b6bc828711d89860a81159e65e6c08c6c4d30b0fb19648bebcf191c3997b  n2.log
16c56891c897a8caf9671b979e0e9ea7bb123358fa61dcf018838f136fb36f36  parity.log
1ef149fa15624a8fabcdf727fea6b89f41db3988a33d88ce2036d2ad4dbac985  probe.log
87bafeb69ac8b9060062f37ecfb55296ac686a403e533df4656a62a00406ac84  test_p21_paper.py.log
~~~

### control.py

~~~python
import json, unittest
from fractions import Fraction as F
from pathlib import Path
from unittest.mock import patch
import test_p21_paper as t
P=t.PP
def rewrite(folder,name,change):
    doc=json.loads((folder/name).read_bytes())
    change(doc)
    data=P.jcs_bytes(doc)+b'\n'
    (folder/name).write_bytes(data)
    manifest=folder/P.SUMS
    manifest.write_text(''.join((P.sha256_hex(data)+'  '+name if line.endswith('  '+name) else line)+'\n' for line in manifest.read_text().splitlines()))
class Controls(unittest.TestCase):
    def setUp(self):
        self.f=t.Paper()
        self.f.setUp()
    def run_trade(self, folder):
        return self.f.execute('run',folder/P.RENEWAL_FILE,folder)
    def test_fee(self):
        f=self.f
        renewal=f.stepf()
        original=f.venue._submit
        def charged(body):
            result=original(body)
            if body['side']=='buy' and result[1]['status']=='filled':
                f.venue.btc-=F('0.000000100')
            return result
        with patch.object(f.venue,'_submit',charged):
            try: code,out=self.run_trade(renewal)
            except SystemExit as e: print('fee refusal',e)
        sides=[json.loads(p['body'])['side'] for p in f.posts()]
        print('fee',sides,'net',str(f.venue.btc),'halt',len(f.journal().of_type('LEDGER_HALT')))
        self.assertEqual(sides,['buy'])
        self.assertGreater(f.venue.btc,0)
    def test_closure(self):
        f=self.f
        r=f.stepf()
        f.journal().append('PRIVATE_FIXTURE_NOTE',{'value':'LOCAL-CANARY'})
        _,o=self.run_trade(r)
        original=P.verify_closure(o)
        self.assertEqual(original['outcome']['certified'],'no')
        self.assertIn(b'LOCAL-CANARY',(o/'journal.jsonl').read_bytes())
        rewrite(o,P.CLOSURE_FILE,lambda d:d.update(orders=[],policy_digest='0'*64))
        self.assertEqual(P.verify_closure(o)['orders'],[])
    def test_renewal(self):
        f=self.f
        r=f.stepf()
        private=Path(t.state_dir_for(f.root,'paper'))/'f3_operational_provenance'
        rewrite(r,P.RENEWAL_FILE,lambda d:d['journal'].update(metadata_seq=999999,head_hash='0'*64))
        P.verify_renewal(r,provenance=private)
        with self.assertRaises(SystemExit): self.run_trade(r)
        for p in private.glob('*.json'): p.unlink()
        with self.assertRaises(FileNotFoundError): P.verify_renewal(r,provenance=private)
    def test_experiment(self):
        f=self.f
        r=f.stepf()
        orig=f.rec
        f.rec=lambda cmd:orig(cmd,experiment_id='OFC165-DIFFERENT')
        with self.assertRaisesRegex(ValueError,'another experiment'): self.run_trade(r)
        self.assertFalse(f.posts())
    def test_replay(self):
        f=self.f
        r=f.stepf()
        f.answer=lambda prompt:'no'
        self.run_trade(r)
        self.run_trade(r)
        print('same renewal admitted twice with separate fixture releases; both declined')
    def test_equity(self):
        f=self.f
        f.stepf()
        f.venue.cash-=F('0.01')
        with self.assertRaisesRegex(SystemExit,'exact adopted policy fields changed'): f.execute('stepf')
        self.assertFalse(f.posts())
    def test_partial(self):
        f=self.f
        r=f.stepf()
        orig=f.venue._submit
        def partial(body):
            if body['side']!='buy': return orig(body)
            smaller=dict(body,qty='0.000001')
            status,order=orig(smaller)
            order.update(qty=body['qty'],status='canceled')
            f.venue.fills[-1].update(order_status='canceled',leaves_qty=f.venue._dec(F(body['qty'])-F(smaller['qty'])))
            return status,order
        with patch.object(f.venue,'_submit',partial):
            try:
                _,o=self.run_trade(r)
                print('partial',P.verify_closure(o)['outcome']['classification'])
            except SystemExit as e: print('partial refusal',e)
        self.assertGreater(f.venue.btc,0)
        self.assertEqual(len(f.posts()),1)
if __name__=='__main__':
    t.setUpModule()
    try: unittest.main(verbosity=2)
    finally: t.tearDownModule()
~~~

### boundary.py

~~~python
import datetime,json
import test_p21_paper as t
from fractions import Fraction
t.setUpModule()
try:
 f=t.Paper(); f.setUp(); r=f.stepf()
 orig=f.rec
 # Express a short, valid D13 release in the synthetic UTC clock domain.
 fmt=lambda ns: datetime.datetime.fromtimestamp(ns//t.NS,datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
 f.clock.sleep(16)
 start=f.clock()
 rec=orig('run',issued_utc=fmt(start-t.NS),expires_utc=fmt(start+t.NS))
 path=f.tmp/'release.json'; path.write_text(json.dumps(rec))
 t.PP.check_release('run',str(path),t.BD.file_sha256(path),lambda:t.COMMIT,start)
 f.rec=lambda cmd:rec
 def answer(prompt):
    f.clock.sleep(2)
    return f.typed[-1]
 f.answer=answer
 submitted=[]
 origsubmit=f.venue._submit
 def stamp(body):
    submitted.append((body['side'],f.clock()-start))
    return origsubmit(body)
 f.venue._submit=stamp
 f.execute('run',r/t.PP.RENEWAL_FILE,r)
 print('renewal age at invocation 16 s; release lifetime 1 s; accepted synthetic submissions',submitted)
 assert submitted[0][0]=='buy' and submitted[0][1]>=2*t.NS
 f=t.Paper();f.setUp();f.stepf()
 orig_handle=f.venue.handle
 def changed(method,target,body):
    status,d=orig_handle(method,target,body)
    if target=='/v2/account':d['equity']='2999.99'
    return status,d
 f.venue.handle=changed
 try:f.execute('stepf')
 except SystemExit as e: assert 'exact adopted policy fields changed' in str(e);print('equity-only one-cent difference refused')
 else:raise AssertionError()
finally:t.tearDownModule()
~~~
