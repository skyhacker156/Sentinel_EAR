"""ANTIHYDRA-004-B small exact fixtures: 1,200 orbit steps; random placement checks."""
from fractions import Fraction as Fr
import random, math
lam=Fr(2,3)
def T(a): return (3*a)//2
N=1200; a=[8]
for _ in range(N+400): a.append(T(a[-1]))
w=[x%2 for x in a]; b=[0]
for e in w: b.append(b[-1]+(-1 if e else 2))
def tau(n,d=400):
    t=Fr(0)
    for e in reversed(w[n:n+d]): t=Fr(e,3)+lam*t
    return t
tt=[tau(n) for n in range(0,801)]
# T1 interval identity D(n,m) = 3 sum (tau_j - 2/3) + 6(tau_n - tau_m)
ok=True
for (n,m) in [(0,800),(17,400),(250,251),(333,777)]:
    D=-(b[m]-b[n]); R=3*sum(tt[j]-Fr(2,3) for j in range(n,m))+6*(tt[n]-tt[m])
    ok &= abs(D-R) < Fr(1,10**40)
print("T1 interval identity on 4 windows:",ok)
# T2 placement freedom: for random n and words u with |u| <= log2(a_n)-1 there is y in [a_n,2a_n) with prefix u
rnd=random.Random(7); ok=True
for _ in range(200):
    n=rnd.randrange(10,600); L=rnd.randrange(1,a[n].bit_length()-1); u=[rnd.randrange(2) for _ in range(L)]
    c=sum(e*2**j*3**(L-1-j) for j,e in enumerate(u)); r=(c*pow(3,-L,2**L))%2**L
    y=a[n]+((r-a[n])%2**L); z=y; pw=[]
    for _ in range(L): pw.append(z%2); z=T(z)
    ok &= (a[n]<=y<2*a[n]) and pw==u
print("T2 placement freedom, 200 random (n, u), |u| <= log2(a_n) - 1:",ok)
# T3 no long repeats: if a length-L word occurs at n < n2 then 2^L divides a_n2 - a_n, so L <= log2(a_n2 - a_n)
best=(0,None,None); idx={}
for L in range(8,40):
    seen={}
    found=False
    for n in range(0,N-L):
        key=tuple(w[n:n+L])
        if key in seen:
            n0=seen[key]; found=True
            assert (a[n]-a[n0])%2**L==0 and L <= math.log2(a[n]-a[n0])
            best=(L,n0,n)
        else: seen[key]=n
    if not found: break
L,n0,n2=best
print("T3 longest repeated window in first %d steps: length %d at positions %d and %d; bound log2(a_n2 - a_n1) = %.1f; 3+0.585*n2 = %.1f"%(N,L,n0,n2,math.log2(a[n2]-a[n0]),3+0.585*n2))
# T3b periodic stretch: (0111)^m at position n needs 4m <= 3 + 4*log2(3) + 0.585 n ; longest such stretch in prefix
v=[0,1,1,1]; mx=(0,0)
for n in range(N):
    m=0
    while w[n+4*m:n+4*m+4]==v: m+=1
    if m>mx[0]: mx=(m,n)
print("T3b longest (0111)^m stretch in first %d steps: m=%d at n=%d; bound m <= %.1f"%(N,mx[0],mx[1],(3+4*math.log2(3)+0.585*mx[1])/4))
print("reserve b_%d = %d; log2(a_%d) = %.1f (rigidity horizon)"%(N,b[N],N,math.log2(a[N])))
