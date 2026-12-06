"""Run python3 -B -E -s from candidate harness, checker and template beside this file."""
import contextlib
import hashlib
import io
import json
import sys
from pathlib import Path
from unittest.mock import patch
import rt03_check as c
h=Path.cwd()
base=h.parent/"experiments/sl-pt-001/state_collector/EAR-0025"
sys.path[:0]=list(map(str,[h,h/"tests_i",base/"ofc164",base/"ofc199",base/"ofc218"]))
import test_mkt_headroom as m
P=m.PP
template=json.loads(Path(c.__file__).with_name("FD-D13S_RT03_RELEASE_TEMPLATE.json").read_bytes())
assert (template["candidate_commit"],template["policy_digest"],template["d11r_report_sha256"],template["predecessor_closure_sha256"],template["experiment_id"],template["max_buy_reservation_usd"],template["entry_limit_headroom_bps"])==(c.CANDIDATE,c.POLICY,c.D11R,P.AUTHORIZED_PREDECESSOR_CLOSURE,c.EXPERIMENT,"15.00","5")
assert c.PREDECESSOR_RELEASE==P.AUTHORIZED_PREDECESSOR_RELEASE
m.setUpModule()
try:
    f=m.RT03()
    f.setUp()
    f.pred_sha=c.PREDECESSOR_CLOSURE
    for eid,cap,why in [("UNAUTHORIZED-RT04","15.00","only for experiment"),(c.EXPERIMENT,"20.00","exceeds the FD-C-7R")]:
        rec=f.rec("start",experiment_id=eid,max_buy_reservation_usd=cap,candidate_commit=c.CANDIDATE)
        path=f.tmp/"expired-fixture.json"
        path.write_text(json.dumps(rec))
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        with patch.object(P,"_now",f.clock), patch.object(P.BD,"default_home",return_value=f.home), patch.object(P,"consume_release",wraps=P.consume_release) as consume, patch.object(P,"execute",side_effect=AssertionError("entered execution")) as execute:
            try:
                P.main(["start","--release-record",str(path),"--release-sha256",digest,"--adopt-policy-digest",c.POLICY,"--d11r-report",f.d11r,"--journal-dir",f.root,"--out",str(f.tmp/"out"),"--renewal","fixture","--predecessor-closure","fixture"])
            except SystemExit as exc:
                assert why in str(exc),exc
            else:
                raise AssertionError("admitted")
            assert not consume.called and not execute.called and not list(Path(f.home).rglob("*.consumed"))
            assert not f.journal().of_type("P21_START_AUTHORITY") and not f.journal().of_type("SEND_INTENT") and not f.posts()
            print(eid,cap,"refused; zero consumption/authority/intent/POST")
    for mode,cap in [("fill","15.00"),("cap","10.20"),("deadline","15.00"),("backstop","15.00"),("bad evidence","16.00")]:
        f=m.RT03()
        f.setUp()
        try:
            report=f.tmp/"report.json"
            report.write_text(json.dumps({"proposed_policy":{"digest":f.policy.digest(),"fields":f.policy.fields()}}))
            m.T.BD.record_d11_receipt(f.home,report,m.T.ACCOUNT)
            original_rec=f.rec
            def rec(command,**kw):
                return dict(original_rec(command,**kw),candidate_commit=c.CANDIDATE,
                            d11r_report_sha256=hashlib.sha256(report.read_bytes()).hexdigest())
            f.rec=rec
            real_execute=P.execute
            def fixture_execute(*args,**kw):
                args=list(args)
                args[9]={"commit":c.CANDIDATE,"tree":c.TREE}
                return real_execute(*args,**kw)
            inject=patch.object(P,"execute",fixture_execute)
            inject.start()
            f.addCleanup(inject.stop)
            f.execute("smoke")
            f.rt02_history()
            n=len(f.posts())
            orig=f.stepf
            def step():
                global renewal
                renewal=orig()
                return renewal
            f.stepf=step
            kwargs=dict(experiment_id=c.EXPERIMENT,max_buy_reservation_usd=cap)
            if mode=="deadline":
                kwargs["entry_deadline_utc"]=f.utc(f.clock()-m.NS)
            _,out,sha=f.rt03(send=(m.S_BID,"43740" if mode=="backstop" else m.S_ASK),**kwargs)
            posts=[json.loads(x["body"]) for x in f.posts()[n:]]
            if mode=="fill":
                assert [x["side"] for x in posts]==["buy","sell"] and posts[0]["limit_price"]=="43737.01758" and posts[0]["qty"]=="0.000232851"
            elif mode!="bad evidence":
                assert not posts
            marker=Path(f.home)/"releases"/(sha+".consumed")
            marker.parent.mkdir(exist_ok=True)
            marker.write_text("synthetic")
            capture=io.StringIO()
            with patch.multiple(c,POLICY=f.policy.digest(),D11R=hashlib.sha256(report.read_bytes()).hexdigest(),D15R_RELEASE=f"{1:064x}",PREDECESSOR_CLOSURE=f.rt02_sha,PREDECESSOR_RELEASE=P.AUTHORIZED_PREDECESSOR_RELEASE),contextlib.redirect_stdout(capture):
                rc=c.main(["post","--home",f.home,"--d11r-report",str(report),"--predecessor",str(f.rt02),"--renewal",str(renewal),"--release-sha256",sha,"--out",str(out)])
            lines=capture.getvalue().splitlines()
            fails=[x for x in lines if x.startswith("FAIL")]
            assert (rc==0 and not fails) if mode!="bad evidence" else (rc==1 and len(fails)==1 and "cap evidence" in fails[0]), lines
            print(mode,lines[-1],next(x for x in lines if x.startswith("INFO  START cap")))
        finally:
            f.doCleanups()
finally:
    m.tearDownModule()
