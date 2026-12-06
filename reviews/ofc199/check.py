"""Run with successor harness + tests_i + ofc164 + ofc199 on PYTHONPATH; argv[1] is parent p21_paper.py."""
import hashlib
import importlib.util
import json
import sys
from fractions import Fraction
from pathlib import Path
from unittest.mock import patch
import test_single_start as s
import test_p21_paper as t

P = s.PP
spec = importlib.util.spec_from_file_location("sl_pt_001i.parent_paper", sys.argv[1])
parent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(parent)
parent_pin = "b4a9233d82a95e88a57b4c71674df6db783125f3"
pin = "8b577a331d9fcf1074227e460904a20d8594864d"
t.setUpModule()
try:
    for mode in ("fill", "low_cap", "entry_boundary", "exit_boundary", "same_identity", "second_start"):
        f = s.SingleStart()
        f.setUp()
        def manual(prompt):
            f.clock.sleep(2)
            return f.typed[-1]
        f.answer = manual
        with patch.object(t, "PP", parent), patch.object(t, "COMMIT", parent_pin), patch.object(f.venue, "ask", Fraction(100000)):
            renew = f.stepf()
            _, f.pred = f.execute("run", renew / P.RENEWAL_FILE, renew)
        prior = f.journal().records
        assert len(f.posts()) == 1 and len(f.venue.orders)==1
        order = f.venue.orders[0]
        assert order["status"]=="canceled" and Fraction(order["filled_qty"])==0
        assert json.loads(f.posts()[0]["body"])["time_in_force"]=="ioc"
        assert f.journal().of_type("TERMINAL")[-1]["body"]["outcome"]=="ZERO"
        doc=P.verify_closure(f.pred,journal=prior)
        assert doc["outcome"]["classification"]=="NO_ENTRY"
        f.pred_sha=hashlib.sha256((f.pred/P.CLOSURE_FILE).read_bytes()).hexdigest()
        oldbytes=Path(f.journal().path).read_bytes()
        def forbidden(prompt):
            raise AssertionError("human order prompt in START")
        f.answer=forbidden
        orig=P.AlpacaPaperBroker.submit_order
        now=f.clock()
        def submit(broker,body,send_gate=None):
            def final_gate(*a,**kw):
                if (mode,body["side"]) in (("entry_boundary","buy"),("exit_boundary","sell")):
                    cutoff=now+(300 if body["side"]=="buy" else 1500)*t.NS
                    f.clock.sleep((cutoff-f.clock())/t.NS)
                return send_gate(*a,**kw)
            return orig(broker,body,send_gate=final_gate)
        if mode=="same_identity":
            normal_rec=f.rec
            def reused(command, **over):
                return dict(normal_rec(command, **over), experiment_id=doc["release"]["experiment_id"])
            f.rec=reused
        with patch.object(t,"COMMIT",pin),patch.object(s,"COMMIT",pin),patch.object(P.AlpacaPaperBroker,"submit_order",submit):
            code,out,sha=f.start(max_buy_reservation_usd="10.00" if mode in ("low_cap","second_start") else "15.00")
        rows=f.journal().records
        assert Path(f.journal().path).read_bytes().startswith(oldbytes)
        after=rows[len(prior):]
        sides=[json.loads(r["body"])["side"] for r in f.posts()[1:]]
        assert sides=={"fill":["buy","sell"],"low_cap":[],"entry_boundary":[],"exit_boundary":["buy"],"same_identity":["buy","sell"],"second_start":[]}[mode], sides
        if "boundary" in mode:
            assert any(r["type"]=="SEND_GATE_REFUSED" for r in after)
            assert any(r["type"]=="OP_DEADLINE" for r in after)
        assert all(r["body"]["approver"]=="SINGLE_START:"+sha for r in after if r["type"]=="AUTHORIZATION")
        latency=P.verify_latency(out,journal=rows)
        oldlat=P.derive_latency(prior)["orders"][0]
        assert oldlat["authorization_kind"]=="HUMAN_TYPED" and Fraction(oldlat["proposal_to_authorization_ms"])==2000
        for row in latency["orders"]:
            assert row["authorization_kind"]=="SINGLE_START_MACHINE" and Fraction(row["proposal_to_authorization_ms"])==0
        print(mode, "predecessor IOC canceled ZERO; successor", sides, P.verify_closure(out,journal=rows)["outcome"]["classification"])
        if mode=="second_start":
            f.pred=out
            f.pred_sha=hashlib.sha256((out/P.CLOSURE_FILE).read_bytes()).hexdigest()
            with patch.object(t,"COMMIT",pin),patch.object(s,"COMMIT",pin):
                _,second,other=f.start()
            assert sha!=other and len(f.posts())==3
            print("fresh digest chained to START NO_ENTRY:",P.verify_closure(second,journal=f.journal().records)["outcome"]["classification"])
    P.consume_release(f.home,sha)
    try:
        P.consume_release(f.home,sha)
    except SystemExit as exc:
        assert "already used" in str(exc)
    else:
        raise AssertionError("digest reused")
finally:
    t.tearDownModule()
