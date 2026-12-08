import hashlib
import json
import os
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch
import test_mva001 as m
from sl_pt_001i import live_market, mode_a, order_transport, preflight

P = m.PP
m.setUpModule()
f = m.MVA()
f.setUp()
ident = P.code_identity(Path(P.__file__).parent.parent)
report = f.tmp / "authorized-synthetic-report.json"
report.write_text(json.dumps({"verdict":"PREFLIGHT_PASS","proposed_policy":{
    "kind":"P21_ENVELOPE_POLICY","fields":f.policy.fields(),"digest":f.policy.digest()}}))
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
P.BD.record_d11_receipt(f.home, str(report), m.T.ACCOUNT)
def args(cmd, rec, out):
    path = f.tmp / (cmd + ".json")
    rec.update(candidate_commit=ident[0], d11r_report_sha256=digest(report))
    path.write_text(json.dumps(rec))
    return [cmd,"--release-record",str(path),"--release-sha256",digest(path),"--adopt-policy-digest",
            f.policy.digest(),"--d11r-report",str(report),"--journal-dir",f.root,"--out",str(out)]

with ExitStack() as s:
    for obj, name, value in [(P, "_now", f.clock),(P.BD,"default_home",lambda:f.home),
                (live_market,"LiveMarket",lambda _:f.market),(mode_a,"readonly_broker",lambda _:f.broker(False)),
                (order_transport,"paper_broker",lambda _: (f.broker(True),None)),
                (P.f3_transport,"alpaca_asset_get",lambda headers, stop:f.replay.get(stop))]:
        s.enter_context(patch.object(obj,name,value))
    # Both ends of the synthetic asset evidence use the same monotonic clock.
    execute = P.execute
    def simulated_time(*a, **kw):
        return execute(*a, **kw, monotonic=f.clock)
    s.enter_context(patch.object(P,"execute",simulated_time))
    s.enter_context(patch.dict(os.environ,{preflight.ENV_KEY:"synthetic",preflight.ENV_SECRET:"synthetic"}))
    renewal = f.tmp / "wp04-stepf"
    exp = "SLPT001-RT05"
    assert P.main(args("stepf", f.rec("stepf",experiment_id=exp), renewal)) == 0
    trip = args("trip", f.trip_rec(exp), f.tmp/"wp04-trip") + ["--renewal",str(renewal),"--predecessor-closure",str(f.pred)]
    assert P.main(trip) == 0
    print("synthetic post sides:",f.sides())
