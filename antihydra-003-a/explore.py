from fractions import Fraction as Fr
import math, random
def T(a): return (3*a)//2
def pc(x): return bin(x).count("1")
lam=2/3
def orbit(a0,N):
    a=[a0];
    for _ in range(N): a.append(T(a[-1]))
    return a
def reserve(a):
    b=[0]
    for x in a[:-1]: b.append(b[-1]+(2 if x%2==0 else -1))
    return b
def tails(a,N):  # T_n = (1/3) sum_j w_{n+j} lam^j, float, valid for n <= N-80
    w=[x%2 for x in a]; t=[0.0]*(N+1); acc=0.0
    for n in range(N-1,-1,-1): acc = w[n]/3 + lam*acc; t[n]=acc
    return t
N=4000; a=orbit(8,N); b=reserve(a); t=tails(a,N)
# Candidate A: survival bound T_n <= 1 - (9/19) lam^{b_n}, i.e. frac >= (9/19) lam^b
LL=math.log(lam); r=[math.log(1-t[n]) - math.log(9/19) - b[n]*LL for n in range(N-100)]
print("A: min over n<3900 of log[frac(xi 1.5^n) / ((9/19)(2/3)^b_n)] = %.4f at n=%d (b=%d); n<3000: %.4f, 3000..3900: %.4f"%(min(r),r.index(min(r)),b[r.index(min(r))],min(r[:3000]),min(r[3000:])))
# controls: random 2-adic-like words that survive (random walk conditioned) - ratio distribution; and halting integers
# halting integers a0 in [2,2000]: does the bound fail strictly before the final odd run?
early=0; late=0; halters=0; surv=0; fail_surv=0
lead=[]
for a0 in range(2,2001):
    aa=orbit(a0,1500); bb=reserve(aa); tt=tails(aa,1500)
    h=next((n for n in range(1,1501) if bb[n]<0),None)
    if h is None:
        surv+=1; fail_surv += any(math.log(1-tt[n]) < math.log(9/19)+bb[n]*LL for n in range(1300)); continue
    halters+=1
    # start of final odd run
    s=h-1
    while s>0 and aa[s-1]%2==1: s-=1
    viol=[n for n in range(h) if math.log(1-tt[n]) < math.log(9/19)+bb[n]*LL]
    if viol and viol[0] < s: early+=1; lead.append(s-viol[0])
    elif viol: late+=1
print("A controls a0 in [2,2000], 1500 steps: halters %d, survivors %d (violations among survivors: %d)"%(halters,surv,fail_surv))
print("   halters whose bound fails before the final odd run starts: %d; only inside it: %d; never: %d"%(early,late,halters-early-late))
if lead: lead.sort(); print("   lead time (steps before final run) median %d, max %d"%(lead[len(lead)//2],lead[-1]))
# Candidate B: carries in a + (a>>1)
def carries(x,y):
    c=0;k=0
    while x or y or c:
        s=(x&1)+(y&1)+c; c= s>>1; k+=c; x>>=1;y>>=1
    return k
cs=[carries(a[n],a[n]>>1) for n in range(1500)]
ok=all(pc(a[n+1])==2*pc(a[n])-(a[n]%2)-cs[n] for n in range(1500))
print("B: popcount identity s(a_{n+1}) = 2 s(a_n) - eps_n - c_n holds n<1500:",ok)
L=[a[n].bit_length() for n in range(1500)]
cr=sum(cs[200:1500])/sum(L[200:1500]); pr=sum(pc(a[n]) for n in range(200,1500))/sum(L[200:1500])
rnd=random.Random(1); rc=[]; 
for n in range(200,1500):
    x=rnd.getrandbits(L[n])|(1<<(L[n]-1)); rc.append(carries(x,x>>1))
print("B: carries per bit, orbit %.4f vs random same-size %.4f; popcount per bit orbit %.4f"%(cr,sum(rc)/sum(L[200:1500]),pr))
# correlation of carries with parity and with next parity
import statistics as st
e=[a[n]%2 for n in range(1500)]
def corr(u,v):
    mu,mv=st.mean(u),st.mean(v); su=st.pstdev(u); sv=st.pstdev(v); return sum((x-mu)*(y-mv) for x,y in zip(u,v))/len(u)/su/sv
cn=[cs[n]-L[n]/4 for n in range(1500)]
print("B: corr(c_n - L_n/4, eps_n) %.3f, with eps_{n+1} %.3f"%(corr(cn[200:1499],e[200:1499]),corr(cn[200:1499],e[201:1500])))
# Candidate C: perturbation of neighbours: d_n = T^n(9) - T^n(8) etc; xi gaps
for y0 in (9,10,16,24):
    ay=orbit(y0,1200); d=[ay[n]-a[n] for n in range(1200)]
    g=[d[n]*(2/3)**n for n in range(0,1200,300)]
    print("C: neighbour %d: (2/3)^n (T^n %d - T^n 8) at n=0,300,600,900: %s"%(y0,y0,["%.6f"%x for x in g]))
