"""ANTIHYDRA-005-B: explicit witnesses quoted in the return (exact integers)."""
import math
def T(a): return (3*a)//2
def U(y): return (2*y+y%3)//3
def depth(y):
    d=0
    while y%3!=2:
        if y<=1: return 10**9
        y=U(y); d+=1
    return d
def v2(x):
    r=0
    while x%2==0: x//=2; r+=1
    return r
a=[8]
for _ in range(210): a.append(T(a[-1]))
b=[0]
for x in a: b.append(b[-1]+(-1 if x%2 else 2))
win=lambda n:(7*3**n//2**n+1, 8*3**n//2**n)
def ruin_step(y,B,L):
    r=B
    for i in range(L):
        r+= -1 if y%2 else 2; y=T(y)
        if r<0: return i+1
    return None
lo,hi=win(40)
# the depth-12 bankruptcy candidate at step 40 (horizon 40, reserve 20): y = T^12(z) with z in Z_12
q=1.5**12; zs=range(int(lo/q)-3,int(hi/q)+4)
wit=[]
for z in zs:
    y=z
    for _ in range(12): y=T(y)
    if lo<=y<=hi and depth(y)>=12:
        s=ruin_step(y,20,40)
        if s: wit.append((z,y,depth(y),s))
print("depth>=12 bankruptcy candidates at step 40:",wit)
for z,y,d,s in wit:
    U12=y
    for _ in range(12): U12=U(U12)
    print("  y = %d: depth %d, U^12(y) = %d = z, first passage below 0 at step %d of 40; y - a_40 = %d; v2(z - a_28) = %d (forced shared future parities: %d)"%(y,d,U12,s,y-a[40],v2(z-a[28]) if z!=a[28] else -1,max(0,v2(z-a[28])-12)))
print("a_40 = %d is not a candidate: walk from 20 over 40 steps reaches below 0: %s"%(a[40],ruin_step(a[40],20,40)))
# fastest family maximum
best=(0,0,0)
for n in range(20,201):
    l,h=win(n); B=b[n]; m=2**(B+1); y0=l+((1-l)%m); ys=list(range(y0,h+1,m))
    Kf=1+max(depth(y) for y in ys) if ys else 0
    if Kf>best[0]: best=(Kf,n,len(ys),B)
print("max K_fast over n=20..200: %d at n=%d (J=%d candidates, b_n=%d)"%best)
# inheritance threshold: smallest k with log2(|Z_k|) < k at n = 40
I=hi-lo+1; print("n=40: |Z_k| ~ |I|/1.5^k; first k with log2(|I|/1.5^k + 2) < k:", next(k for k in range(41) if math.log2(I/1.5**k+2)<k), "| candidates sharing >= 1 forced future parity with a_40 at k=12: at most", int(2*(I/1.5**12+2)/2**13)+1)
