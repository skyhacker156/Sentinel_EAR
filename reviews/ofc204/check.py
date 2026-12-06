"""Run from corrected harness, with tests_i, ofc164 and ofc199 on PYTHONPATH.
Pass the b4a9233 harness/sl_pt_001i/p21_paper.py as argv[1].
"""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path
from unittest.mock import patch
import test_single_start as s
import test_p21_paper as t

P = s.PP
historical = "962e94dc14289492ee74b94686efef1b02409b0651004c7d82e475375cb38734"
release = "3332fc3dc458311b1700d3d653ad30bdf123589aa6e5f04de4b3df82a0e08a5d"
assert (P.AUTHORIZED_PREDECESSOR_CLOSURE, P.AUTHORIZED_PREDECESSOR_RELEASE) == (historical, release)
spec = importlib.util.spec_from_file_location("sl_pt_001i.parent_paper", sys.argv[1])
parent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(parent)

def counts(f):
    return tuple(len(f.journal().of_type(k)) for k in ("P21_START_AUTHORITY","SEND_INTENT")) + (len(f.posts()),)

def refuse(f, call, reason):
    before = counts(f)
    try:
        call()
    except (ValueError, SystemExit) as exc:
        assert reason in str(exc), str(exc)
    else:
        raise AssertionError("unexpected admission: "+reason)
    assert counts(f)==before
    print("REFUSED", reason, "delta authority/intent/POST = 0/0/0")

t.setUpModule()
try:
    for mode in ("fill","chain"):
        f=s.SingleStart()
        f.setUp()
        with patch.object(t,"PP",parent), patch.object(f.venue,"ask",f.venue.ask+1000):
            folder=f.stepf()
            _,f.pred=f.execute("run", folder/P.RENEWAL_FILE, folder)
        file=f.pred/P.CLOSURE_FILE
        old=file.read_bytes()
        f.pred_sha=hashlib.sha256(old).hexdigest()
        prior=P.verify_closure(f.pred,journal=f.journal().records)
        assert len(f.posts())==1 and json.loads(f.posts()[0]["body"])["time_in_force"]=="ioc"
        assert f.venue.orders[0]["status"]=="canceled" and f.venue.orders[0]["filled_qty"]=="0"
        assert f.journal().of_type("TERMINAL")[-1]["body"]["outcome"]=="ZERO"
        assert prior["outcome"]["classification"]=="NO_ENTRY"
        prefix=Path(f.journal().path).read_bytes()
        def no_input(prompt):
            raise AssertionError("unexpected human input")
        f.answer=no_input
        refuse(f,lambda:f.start(),"not the authorized OFC-197 closure")
        with patch.object(P,"AUTHORIZED_PREDECESSOR_CLOSURE",f.pred_sha):
            refuse(f,lambda:f.start(),"not the authorized historical manual D13 attempt")
            with patch.object(P,"AUTHORIZED_PREDECESSOR_RELEASE",prior["release"]["sha256"]):
                refuse(f,lambda:f.start(experiment_id=prior["release"]["experiment_id"]),"successor experiment id must differ")
                if mode=="fill":
                    _,out,sha=f.start()
                    assert [json.loads(r["body"])["side"] for r in f.posts()[1:]]==["buy","sell"]
                    assert P.verify_closure(out,journal=f.journal().records)["outcome"]["classification"]=="ROUND_TRIP_COMPLETED_FLAT"
                    auth=f.journal().of_type("AUTHORIZATION")[-2:]
                    assert all(r["body"]["approver"]=="SINGLE_START:"+sha for r in auth)
                    print("POSITIVE synthetic BUY/SELL, flat, zero human order prompts")
                else:
                    with patch.object(f.venue,"ask",f.venue.ask+1000):
                        _,out,sha=f.start()
                    assert P.verify_closure(out,journal=f.journal().records)["outcome"]["classification"]=="NO_ENTRY"
                    assert len(f.posts())==2 and f.venue.orders[-1]["status"]=="canceled"
                    refuse(f,lambda:f.start(experiment_id="NEW-RT03"),"no chaining")
                    f.pred=out
                    f.pred_sha=hashlib.sha256((out/P.CLOSURE_FILE).read_bytes()).hexdigest()
                    refuse(f,lambda:f.start(experiment_id="NEW-RT03"),"not the authorized OFC-197 closure")
        assert file.read_bytes()==old and Path(f.journal().path).read_bytes().startswith(prefix)
finally:
    t.tearDownModule()
