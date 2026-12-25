"""The E2 defects on a given version. Usage: python -I -B records/defects.py <package folder>"""
import sys,os,json,tempfile,math
root=os.path.abspath(sys.argv[1])
sys.path[:0]=[root+"/src",root+"/vendor"]
import cp_calendar as K,cp_main as M,cp_core as X,cp_report as R,cp_stats as S,inspect,hashlib
clock=K.Clock();D8=K.load_sessions();month={}
for d in D8: month.setdefault(d[:7],[]).append('{"t":"%s","o":7,"h":8.5,"l":6.25,"c":7.75,"v":11}'%K.iso(clock.epoch(d,9,30)))
import urllib.parse as U
def run(rule):
    b=tempfile.mkdtemp();calls=[]
    def get(url,c):
        calls.append(url);q=dict(U.parse_qsl(U.urlsplit(url).query));st,t=rule(q["start"][:7],q.get("page_token"),len(calls));return st,t.encode(),{},0.0
    open(b+"/E3_AUTHORIZATION.txt","w").write("STAGE=E3\nCODE_SHA256=%s\nE2_PASS_COMMIT=%s\nFOUNDER_DISPATCH=SYNTHETIC\nENG_HOLDOUT_ADJUDICATION_COMMIT=%s\n"%("a"*64,"b"*40,"c"*40))
    kw={"identity":lambda:"a"*64} if "identity" in inspect.signature(M.run_acquire).parameters else {}
    rc,out,_=M.run_acquire(b,"a"*64,("K"*10,"S"*10),get,lambda s:None,**kw);return b,rc,out,calls
pg=lambda r,t:'{"bars":{"SPY":[%s]},"next_page_token":%s}'%(",".join(r),"null" if t is None else '"%s"'%t)
_,rc,out,calls=run(lambda m,t,n:(200,'{"bars":{},"next_page_token":"T"}') if n<=3 else (403,""))
print("1. T,T,T then 403:   requests sent",len(calls),"distinct",len(set(calls)),"ended",out["ended"])
b,rc,out,calls=run(lambda m,t,n:(200,pg(month[m],None).replace('"v":11','"v":NaN',1 if n==1 else 0)))
print("2. bare NaN volume:  exit",rc,"requests",len(calls),"integrity",out["integrity"]["overall"])
def q(ex,e=None):
    B=[(3.0,)*4]*390
    for k,x in zip((30,100,170),ex):
        B[k],B[k+5],B[k+15]=(2.0,)*4,(3.5,)*4,(float(x),)*4
        if e: B[k+7]=(e,)*4
    return B
r=R.compute(X.scan_all([q((4,5,11))]),D8[:1])["arms"]["C"];print("3a. one session:     SE",r["se"],"t",r["t"])
r=R.compute(X.scan_all([q((3,),1e-310)]),D8[:1])["arms"]["C"];print("3b. nonfinite return: mean",r["mean"],"share_positive",r["share_positive"],"win",r["mean_win"],"loss",r["mean_loss"])
r=R.compute(X.scan_all([q((4,5,11))]*2),D8[:2])["arms"]["C"];print("4. two identical extreme sessions: SE",r["se"],"t",r["t"])
