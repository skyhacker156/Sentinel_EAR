import sys
from unittest.mock import patch
from fractions import Fraction as F
import test_mva001 as t

variant = sys.argv[1]
P, R = t.PP, t.R
t.setUpModule()
if variant in ("base","M1"):
    e = R.expect(R.Checkpoint(F(3000),F(0),0,"a"), [])
    o = R.Observed(F(2985),F(0),F(0),0,0,0,True,0,0)
    profile = R.VenueProfile(*[F(1,100)]*7)
    v = R.reconcile(e,o,profile,0,1)
    assert v.status == "BREACH" and not R.delayed(v,e,o,[{"type":"FILL","body":{}}],profile,0,1)
    print(variant, "no-fill mismatch: BREACH, no reread")
if variant == "M1":
    sys.exit()
for mode in ("invalid","unverified","halt","ambiguous","historical"):
    f=t.MVA()
    f.setUp()
    handle, submit, append = f.venue.handle, f.venue._submit, P.Journal.append
    def response(method,target,body):
        code, rows = handle(method,target,body)
        if "/activities/FILL" in target and f.sides()==["buy","sell"]:
            if mode=="invalid":
                rows=[dict(r,qty="0") if r.get("side")=="sell" else r for r in rows]
            if mode=="unverified": return 503, {}
        return code, rows
    def send(body):
        if mode=="ambiguous" and body["side"]=="buy": raise TimeoutError("synthetic missing ack")
        return submit(body)
    def record(j,kind,body):
        if kind=="P21_ATTEMPT_END" and mode in ("halt","historical"):
            append(j,"LEDGER_HALT" if mode=="halt" else "FILLS_INVALID",{"why":"synthetic isolated marker","coid":"synthetic"})
        return append(j,kind,body)
    f.venue.handle, f.venue._submit = response, send
    with patch.object(P.Journal,"append",record):
        o=f.trip("SLPT001-RT05")
    marker={"invalid":"FILLS_INVALID","unverified":"FILLS_UNVERIFIED","halt":"LEDGER_HALT","historical":"FILLS_INVALID"}.get(mode)
    assert o["unresolved"] and (not marker or marker in o["unresolved"]), (mode,o)
    posts=len(f.posts())
    def trial(action):
        try: action()
        except (ValueError,SystemExit) as exc: return str(exc).split(" (P2.1")[0][:180]
        return "ACCEPT"
    rec=f.trip_rec("SLPT001-RT06")
    check=lambda:P.check_predecessor(f.J(),f.pred,rec,"6"*64)
    first=trial(check)
    disp=trial(f.dispose)
    after=trial(check)
    print(variant, mode, "initial="+first,"disposition="+disp,"successor="+after,"dispositions="+str(len(f.of("TRIP_DISPOSITION"))),"extra_posts="+str(len(f.posts())-posts),flush=True)
    assert first!="ACCEPT" and len(f.posts())==posts
    if variant=="base": assert disp!="ACCEPT" and after!="ACCEPT" and not f.of("TRIP_DISPOSITION")
