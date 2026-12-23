from fractions import Fraction as Fr
import math
lam=Fr(2,3); H=Fr(2,3); L3=Fr(1,3)
def T(a): return (3*a)//2
a=8; A=[8]
for _ in range(1100): A.append(T(A[-1]))
w=[x%2 for x in A]
def tau_from(n,depth=600):
    t=Fr(0)
    for e in reversed(w[n:n+depth]): t=Fr(e,3)+lam*t
    return t
b=[0]
for e in w: b.append(b[-1]+(-1 if e else 2))
def greedy_zero(t,r,steps=3000):
    word=[]
    for n in range(steps):
        e=1 if t>H else 0
        word.append(e); t=3*t/2-Fr(e,2); r+= -1 if e else 2
        if r<0: return n+1, word
    return None, word
# 1. the step-49 trajectory from tau_0(8): run lengths vs size bound 3 + 0.585*position
h,wd=greedy_zero(tau_from(0),0)
runs=[];i=0
while i<len(wd):
    if wd[i]==1:
        j=i
        while j<len(wd) and wd[j]==1: j+=1
        runs.append((i,j-i)); i=j
    else: i+=1
print("R0 halting trajectory from tau_0(8): halts at",h,"| odd runs (start,len):",runs)
print("   satisfies size bound len <= 3 + 0.585*start for every run:",all(l<=3+0.585*s for s,l in runs), "| max run",max(l for _,l in runs))
# 2. 'true parities for K steps, then R0': halting found by greedy-zero for each K
worst=0; fails=[]
for K in range(0,301,5):
    hh,_=greedy_zero(tau_from(K,500),b[K],steps=5000)
    if hh is None: fails.append(K)
    else: worst=max(worst,hh)
print("K-step-true then free (K=0,5,...,300): halting branch found for all except",fails,"| longest time to halt after K:",worst)
# 3. local non-depletion constraint 'every odd run <= 2' : false for 8 (first violation)
i=0
while not (w[i]==w[i+1]==w[i+2]==1): i+=1
print("odd run of length >= 3 in 8's word first at step",i)
# 4. periodic R0 words (0 1^k)^inf: rate k/(k+1); their points in [0,1]
for k in (2,3,4,6):
    u=[0]+[1]*k; p=len(u); c=sum(e*2**j*3**(p-1-j) for j,e in enumerate(u)); x=Fr(c,3**p-2**p)
    print("(0 1^%d)^inf: tau* = %s = %.4f, in [0,1]: %s, odd density %.3f, reserve drift per block %d"%(k,x,float(x),0<=x<=1,k/(k+1),2-k))
