"""Run from candidate harness with tests_i, ofc164, ofc199 and ofc218 on PYTHONPATH."""
import hashlib
import json
from fractions import Fraction as F
from pathlib import Path
import test_mkt_headroom as m
P = m.PP
m.setUpModule()
try:
    for mode in ("recorded", "over_limit", "other_id", "above_cap", "fixed_cap"):
        f=m.RT03()
        f.setUp()
        try:
            f.rt02_history()
            prefix=Path(f.journal().path).read_bytes()
            n=len(f.posts())
            def forbidden(_):
                raise AssertionError("human order prompt")
            f.answer=forbidden
            eid="UNAUTHORIZED-RT04" if mode=="other_id" else "SLPT001-P21-RT03"
            cap="20.00" if mode=="above_cap" else "15.00"
            send=("43706.70","43717.82")
            if mode=="over_limit":
                send=("43706.70","43737.03")
            if mode in ("above_cap","fixed_cap"):
                f.market.ask=f.venue.ask=F(350000)
                f.market.bid=f.venue.bid=F(349990)
                send=("349990","350000")
            record=f.rec("start",experiment_id=eid,max_buy_reservation_usd=cap)
            path=f.tmp/"scope.json"
            path.write_text(json.dumps(record))
            P.check_release("start",path,hashlib.sha256(path.read_bytes()).hexdigest(),lambda:m.COMMIT,f.clock())
            _,out,sha=f.rt03(send=send,experiment_id=eid,max_buy_reservation_usd=cap)
            posts=[json.loads(r["body"]) for r in f.posts()[n:]]
            rows=f.journal().records
            marker=max(r["seq"] for r in rows if r["type"]=="P21_PAPER_EXPERIMENT")
            def bodies(k):
                return [r["body"] for r in rows[marker:] if r["type"]==k]
            if posts:
                b=dict(bodies("PROPOSAL")[0])
                pid=b.pop("proposal_id")
                assert hashlib.sha256(P.jcs_bytes(b)).hexdigest()==pid
                intent=bodies("SEND_INTENT")[0]
                assert intent["proposal_id"]==bodies("AUTHORIZATION")[0]["proposal_id"]==pid
                assert intent["request"]==posts[0] and posts[0]["limit_price"]==b["L"] and posts[0]["qty"]==b["q"]
                assert bodies("AUTHORIZATION")[0]["approver"]=="SINGLE_START:"+sha
                print(mode, eid, cap, b["L"], b["q"], b["R"], [p["side"] for p in posts])
            else:
                assert not bodies("SEND_INTENT")
                print(mode,eid,cap,"no POST or intent",len(bodies("PROPOSAL")),"proposals")
            assert Path(f.journal().path).read_bytes().startswith(prefix)
            if mode=="recorded":
                assert len(posts)==2 and posts[1]["limit_price"]=="43706.7"
                assert F(b["R"])==F("10.21") and F(posts[0]["limit_price"])>=F(send[1])
            if mode=="over_limit":
                assert not posts and len(bodies("PROPOSAL"))==1
        finally:
            f.doCleanups()
finally:
    m.tearDownModule()
