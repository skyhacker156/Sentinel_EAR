"""ANTIHYDRA-001-A small checks. Not a search: finite verification of the lemmas only.
Identities for a < 20001, the bijection and survival counts for N <= 16, 3000 trajectory steps."""
from fractions import Fraction as Fr
from collections import Counter
def step(a,b): return (3*a)//2, (b+2 if a%2==0 else b-1)
def v2(x):
    r=0
    while x%2==0: x//=2; r+=1
    return r
bad=0
for a in range(2,20001,2):
    r=v2(a); x=a; k=0
    while x%2==0: x=(3*x)//2; k+=1
    bad += (k!=r) or (x!=3**r*a//2**r)
print("Lemma 2 (even block) failures, even a < 20001:",bad)
disp=corr=0
for a in range(3,20001,2):
    x=a; k=0
    while x%2==1: x=(3*x)//2; k+=1
    r1=v2(a+1); disp += (k!=r1) or (x!=3**r1*(a+1)//2**r1-1)
    r2=v2(a-1); corr += (k!=r2) or (x!=3**r2*(a-1)//2**r2+1)
print("odd block failures, odd 3 <= a < 20001: dispatch form",disp,"| Lemma 3 form",corr)
print("a=3: floor(9/2) =",(3*3)//2,"| dispatch form predicts",3**2*4//4-1)
for N in range(1,17):
    seen=set(); surv=0
    for a0 in range(2**N):
        a,b,eps,alive=a0,0,[],True
        for _ in range(N):
            eps.append(a%2); a,b=step(a,b)
            if b<0: alive=False
        seen.add(tuple(eps)); surv+=alive
    dist=Counter({0:1})
    for _ in range(N):
        nd=Counter()
        for s,c in dist.items():
            nd[s+2]+=c
            if s-1>=0: nd[s-1]+=c
        dist=nd
    print("N=%2d  distinct parity vectors %6d of %6d | surviving residues %6d | +2/-1 paths >= 0: %6d"%(N,len(seen),2**N,surv,sum(dist.values())))
print("limit: survival (3-sqrt5)/2 = %.6f, halting (sqrt5-1)/2 = %.6f"%((3-5**.5)/2,(5**.5-1)/2))
a,b=8,0; mb=10**9
for n in range(1,3001):
    a,b=step(a,b); mb=min(mb,b)
    if n in (10,100,1000,3000): print("n=%4d  b=%4d  min b=%d  bits(a)=%4d  b/n=%.3f  bits/n=%.3f"%(n,b,mb,a.bit_length(),b/n,a.bit_length()/n))
a=8; eps=[]
for n in range(400): eps.append(a%2); a=(3*a)//2
xi = 8 - Fr(1,3)*sum(Fr(e)*Fr(2,3)**k for k,e in enumerate(eps))
a=8; ok=True
for n in range(200):
    T=a-xi*Fr(3,2)**n; ok &= (0 < T+Fr(1,10**30)) and (T < 1+Fr(1,10**30)); a=(3*a)//2
print("xi ~ %.15f ; 0 < a_n - xi(3/2)^n < 1 for n < 200 (400-term truncation):"%float(xi), ok)
a,b=8,0; worst=10**9; cnt=0; n=0
while n<3000:
    if a%2==1:
        s=v2(a-1); worst=min(worst,b-s); cnt+=1
        for _ in range(s): a,b=step(a,b); n+=1
    else:
        a,b=step(a,b); n+=1
print("odd blocks in first 3000 steps:",cnt,"| min (reserve before - block length):",worst)
