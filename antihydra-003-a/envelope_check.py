"""Exact check of the survivor envelope V(B) = 3 - (27/19)(2/3)^B on finite horizons."""
from fractions import Fraction as Fr
lam=Fr(2,3)
def V(B): return 3-Fr(27,19)*lam**B
K=18
for B in range(0,5):
    best=None
    # dynamic programming over horizon K: max of sum_{j<K} w_j lam^j over words keeping reserve >= 0
    from functools import lru_cache
    @lru_cache(None)
    def F(r,k):
        if k==K: return Fr(0)
        opts=[lam*F(r+2,k+1)]
        if r>=1: opts.append(1+lam*F(r-1,k+1))
        return max(opts)
    fin=F(B,0)
    print("B=%d  finite-horizon max %.10f  <=  V(B) %.10f  <=  finite max + 3*lam^K %.10f :"%(B,float(fin),float(V(B)),float(fin+3*lam**K)), fin<=V(B)<=fin+3*lam**K)
for B in range(0,6):
    o1=lam*V(B+2); o2=(1+lam*V(B-1)) if B>=1 else None
    print("Bellman B=%d: V=%s  max(option0, option1)=%s  holds: %s"%(B,V(B),max(o1,o2) if o2 is not None else o1,V(B)==(max(o1,o2) if o2 is not None else o1)))
# 2-adic point of (011)^infinity and its real value
c=0*1*9+1*2*3+1*4*1; x=Fr(c,27-8)
print("(011)^inf: 2-adic point c/(3^3-2^3) =",x,"| real value (1/3) V(0) =",V(0)/3,"| equal:",x==V(0)/3)
