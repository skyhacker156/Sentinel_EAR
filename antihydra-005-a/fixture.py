"""ANTIHYDRA-005-A small exact fixtures (no long orbit computation)."""
import random, math
def T(a): return (3*a)//2
def U(y): return (2*y + y%3)//3          # inverse of T on y mod 3 != 2
def depth(y):                              # number of valid preceding steps
    d=0
    while y%3!=2:
        if y==0 or y==1: return math.inf  # fixed points have infinite past
        y=U(y); d+=1
    return d
# 1. P_k is a union of exactly 2^k classes mod 3^k
for k in range(1,9):
    R={r for r in range(3**k) if all((lambda z:[(z:=U(z)) if j else z for j in range(1)])(0) is not None for _ in [0])}
    R=set()
    for r in range(3**k):
        z=r; ok=True
        for _ in range(k):
            if z%3==2: ok=False;break
            z=U(z)
        if ok: R.add(r)
    img=set()
    for z in range(0,3**k*3):
        y=z
        for _ in range(k): y=T(y)
        img.add(y)
    brute=all(((y in img)==(y%3**k in R)) for y in range(0,3**k*2))
    if k in (1,2,4,8): print("P_%d: residue classes mod 3^%d = %d (2^k = %d); matches T^k(N) on [0, 2*3^k): %s"%(k,k,len(R),2**k,brute))
# F_{L,B}: words of length L whose walk from B reaches -1
def N_LB(L,B):
    cnt=0
    for v in range(2**L):
        r=B
        for i in range(L):
            r+= -1 if (v>>i)&1 else 2
            if r<0: cnt+=1;break
    return cnt
def classes_F(L,B):
    S=set()
    for x in range(2**L):
        r=B; y=x
        for _ in range(L):
            r+= -1 if y%2 else 2; y=T(y)
            if r<0: S.add(x);break
    return S
# 3/4. complete-period CRT count
for (k,L,B) in [(2,5,0),(3,7,1),(4,8,2)]:
    R=[r for r in range(3**k) if (lambda r: all(((r:= (r if j==0 else U(r)))%3!=2) for j in range(k)))(r)]
    # recompute R properly
    R=set()
    for r in range(3**k):
        z=r; ok=True
        for _ in range(k):
            if z%3==2: ok=False;break
            z=U(z)
        if ok: R.add(r)
    S=classes_F(L,B); M0=random.Random(1).randrange(10**6); per=2**L*3**k
    c=sum(1 for y in range(M0,M0+per) if y%3**k in R and y%2**L in S)
    print("CRT k=%d L=%d B=%d: count over one full period %d = 2^k * N_{L,B} = %d * %d = %d: %s"%(k,L,B,c,2**k,N_LB(L,B),2**k*N_LB(L,B),c==2**k*N_LB(L,B)))
# 2. short-interval count of P_k is deterministic up to O(1)
for k in (5,8,10):
    X=10**6; cnt=sum(1 for z in range(0,X) if X <= (lambda z:[z:=T(z) for _ in range(k)][-1])(z) < 2*X)
    print("short interval [10^6, 2*10^6): |P_%d| = %d vs (2/3)^k * X = %.1f"%(k,cnt,X*(2/3)**k))
# orbit facts: depth of a_n is exactly n
a=[8]
for _ in range(60): a.append(T(a[-1]))
print("depth(a_n) == n for n <= 60:", all(depth(a[n])==n for n in range(61)))
# 6. partial depth adds nothing below the horizon: realise dangerous words inside T^k([a_{n-k}, 2a_{n-k}))
rnd=random.Random(5); ok=True; tested=0
for _ in range(60):
    n=rnd.randrange(30,60); k=rnd.randrange(1,10); m=n-k
    Lmax=a[m].bit_length()-1-k
    B=rnd.randrange(0,max(1,Lmax//3))
    if Lmax < B+4: continue
    # dangerous word: random prefix keeping reserve >= 0, then odd steps until the reserve passes -1
    u=[]; r=B
    while len(u) < Lmax-(r+1) and rnd.random()<0.8:
        e=rnd.randrange(2)
        if r-1<0 and e==1: e=0
        u.append(e); r+= -1 if e else 2
    if len(u)+r+1>Lmax: continue
    u+= [1]*(r+1)
    past=[rnd.randrange(2) for _ in range(k)]; word=past+u; K=len(word)
    c=sum(e*2**j*3**(K-1-j) for j,e in enumerate(word)); res=(c*pow(3,-K,2**K))%2**K
    z=a[m]+((res-a[m])%2**K); y=z; got=[]
    for _ in range(K): got.append(y%2); y=T(y)
    ok &= (a[m] <= z < 2*a[m]) and got==word; tested+=1
print("partial depth: %d random (n,k,dangerous word) realised by z in [a_{n-k}, 2a_{n-k}) whose T^k-image carries the word: %s"%(tested,ok))
# 5. the founder's step-40 example
n=40; b40=sum(-1 if x%2 else 2 for x in a[:n])
lo=7*3**40//2**40+1; hi=8*3**40//2**40
print("step 40: reserve b_40 = %d; elementary bounds (a_0-1)(3/2)^n + 1 <= a_n <= a_0 (3/2)^n give [%d, %d]; a_40 = %d"%(b40,lo,hi,a[40]))
cands=[y for y in range(lo - (lo-1)%2**21 + 2**21 if (lo-1)%2**21 else lo, hi+1, 2**21)]
cands=[y for y in range(1+((lo-1+2**21-1)//2**21)*2**21, hi+1, 2**21)]
print("   integers there with 21 consecutive odd steps (y = 1 mod 2^21):",len(cands))
for y in cands: print("     %d  valid preceding steps %s"%(y,depth(y)))
# expected count of depth-5 survivors among them, and what depth k costs for all ruin modes within 40 steps
print("   (2/3)^5 * 6 = %.2f expected members of P_5 among six terms of an AP with difference 2^21 (coprime to 3)"%(6*(2/3)**5))
def ruin40(y,B=20,L=40):
    r=B
    for _ in range(L):
        r+= -1 if y%2 else 2; y=T(y)
        if r<0: return True
    return False
for k in (4,8,12,16):
    zlo=int(lo*(2/3)**k)-2; zhi=int(hi*(2/3)**k)+3; cnt=0; tot=0
    for z in range(max(zlo,0),zhi):
        y=z
        for _ in range(k): y=T(y)
        if lo<=y<=hi:
            tot+=1; cnt+=ruin40(y)
    print("   depth >= %2d: %7d candidates in the step-40 interval, %4d of them ruin within 40 steps from reserve 20"%(k,tot,cnt))
