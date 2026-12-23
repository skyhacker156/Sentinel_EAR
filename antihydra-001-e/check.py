"""ANTIHYDRA-001-E finite exact checks. No search beyond 3000 orbit steps and words of length <= 16."""
from fractions import Fraction as Fr
from math import comb
def T(a): return (3*a)//2
def par(x):  # parity of a 2-adic rational with odd denominator
    return x.numerator % 2
def T2(x): return (3*x - par(x))/2
def c(u):
    n=len(u); return sum(e*2**j*3**(n-1-j) for j,e in enumerate(u))
# L1 exact identity 3^n a0 = 2^n a_n + c(u)
a=8; u=[]; ok=True
for n in range(1,301):
    u.append(a%2); a=T(a); ok &= (3**n*8 == 2**n*a + c(u))
print("L1 3^n*8 = 2^n*a_n + c(u_n), n<=300:", ok)
# L2 2-adic expansion: 8 = (1/3) sum w_j (2/3)^j in Z_2, checked modulo 2^200 using 400 terms
K=200; s=sum(e*pow(2,j,2**K)*pow(3,-(j+1),2**K) for j,e in enumerate(u[:K]))%2**K
print("L2 (1/3) sum_{j<200} w_j (2/3)^j = 8 mod 2^200:", s==8)
# real side
R=sum(Fr(e)*Fr(2,3)**j for j,e in enumerate(u)); print("L2 real sum ~ %.12f = 3(8 - xi), xi ~ %.12f"%(float(R), 8-float(R)/3))
# T3 periodic words: same rational in both completions; 2-adic fixed point
for w in ([0,0,1],[0,1],[0,0,1,1,0],[0,0,0,1,1]):
    p=len(w); xs=Fr(c(w),3**p-2**p); x=xs
    for e in w: assert par(x)==e; x=T2(x)
    real=Fr(1,3)*sum(Fr(e)*Fr(2,3)**j for j,e in enumerate(w))/(1-Fr(2,3)**p)
    print("T3 word",w,"x* =",xs,"| T^p x* = x*:",x==xs,"| real sum equals:",real==xs,"| x* in [0,1]:",0<=xs<=1)
# T3 converse on small denominators: periodic <=> orbit bounded <=> x in [0,1] eventually
bad=0
for d in range(1,60,2):
    for p in range(-3*d,4*d+1):
        x=Fr(p,d); seen=set(); per=False
        for _ in range(400):
            if x in seen: per=True;break
            seen.add(x); x=T2(x)
            if abs(x)>10**6: break
        bad += per != (0<=x<=1)
print("T3 rationals p/d, d<60 odd, |p|<=4d: periodic exactly when orbit enters [0,1]; mismatches:",bad)
# T4 repetition theorem w^k <=> 2^{kp} | Delta
okr=True
for w in ([1],[0,1],[0,0,1],[1,0,1,1]):
    p=len(w); cw=c(w)
    for x in range(1,3000):
        D=(3**p-2**p)*x-cw; y=x; k=0
        while True:
            seg=[]
            for _ in range(p): seg.append(y%2); y=T(y)
            if seg!=w: break
            k+=1
            if k>40: break
        v=0; t=D
        while t!=0 and t%2==0: t//=2; v+=1
        okr &= (k == (v//p if D!=0 else 41) or (k>40 and D==0))
print("T4 w^k occurs at x iff 2^{kp} | (3^p-2^p)x - c(w), x<3000, four words:", okr)
# T5 first passage: lengths 3m+1, Fuss-Catalan counts, residue sets
for m in range(0,6):
    n=3*m+1; cnt=0; res=set()
    for v in range(2**n):
        w=[(v>>j)&1 for j in range(n)]; b=0; fp=None
        for i,e in enumerate(w):
            b+= -1 if e else 2
            if b<0: fp=i+1; break
        if fp==n: cnt+=1; res.add(c(w)%2**n)
    other=[]
    print("T5 m=%d n=%2d first-passage words %4d, Fuss-Catalan %4d, distinct residues %4d, 8*3^n mod 2^n in set: %s"%(m,n,cnt,comb(n,m)//n if m else 1,len(res),(8*3**n)%2**n in res))
h=sum(Fr(comb(3*m+1,m),3*m+1)/2**(3*m+1) for m in range(60)); print("T5 sum of first-passage masses, 60 terms: %.9f vs (sqrt5-1)/2 = %.9f"%(float(h),(5**.5-1)/2))
# no first passage at lengths not 1 mod 3
print("T5 any first passage at length not = 1 mod 3 for n<=15:", any(
    (lambda w: (lambda bs: min(bs)<0 and bs.index(min(bs))==n-1 and min(bs[:-1]+[0])>=0)([sum((-1 if e else 2) for e in w[:i+1]) for i in range(n)]))([(v>>j)&1 for j in range(n)])
    for n in range(1,16) if n%3!=1 for v in range(2**n)))
