import sys,statistics as st
import os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'tests'))
import synth,numpy as np,cp_core as X,cp_stats as S
tc=[];tx=[]
for seed in range(1000,1080):
    rng=np.random.default_rng(seed)
    ev=X.scan_all([synth.walk(rng) for _ in range(700)]).events
    f=[e for e in ev if e.F]
    tc.append(S.mean_test([e.B6 for e in f],[e.s for e in f])["t"]); tx.append(S.contrast_test([e.B6 for e in ev],[e.s for e in ev],[e.F for e in ev])["t"])
for n,t in(("t(C)",tc),("t(C-H)",tx)): print(n,"n=%d mean=%.3f sd=%.3f share>=2.24=%.3f"%(len(t),st.mean(t),st.stdev(t),sum(x>=2.24 for x in t)/len(t)))
