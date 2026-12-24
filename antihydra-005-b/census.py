"""ANTIHYDRA-005-B driver. Exact integers throughout. Calls ./window (window.c) for full-window censuses.
Definitions (n = step, B = b_n = actual reserve of the orbit of 8 at step n, L = horizon):
  I_n   = [floor(7*3^n/2^n)+1, floor(8*3^n/2^n)]      elementary growth window, contains a_n
  P_k   = T^k(N) = integers with >= k valid preceding steps
  F     = integers whose walk from reserve B goes below 0 within L steps
  R_k   = |P_k & F & I_n|,   K = min{k : R_k = 0}"""
import subprocess, math
from fractions import Fraction as Fr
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
NMAX=200
a=[8]
for _ in range(NMAX+5): a.append(T(a[-1]))
b=[0]
for x in a: b.append(b[-1]+(-1 if x%2 else 2))
def win(n): return 7*3**n//2**n+1, 8*3**n//2**n
def survivors(L,B):                      # exact number of +2/-1 words of length L that keep reserve >= 0 from B
    cur={B:1}
    for _ in range(L):
        nxt={}
        for r,c in cur.items():
            nxt[r+2]=nxt.get(r+2,0)+c
            if r>=1: nxt[r-1]=nxt.get(r-1,0)+c
        cur=nxt
    return sum(cur.values())
def run(lo,hi,B,L):
    out=subprocess.run(["./window",str(lo),str(hi),str(B),str(L)],capture_output=True,text=True,check=True).stdout.split("\n")
    parse=lambda s: {int(p.split(":")[0]):int(p.split(":")[1]) for p in s.split()[1:]}
    return parse(out[0]), parse(out[1])
def tail(h,k): return sum(c for d,c in h.items() if d>=k)
def K_of(ruinh): return 1+max(ruinh) if ruinh else 0
print("== 1. Reproduction at n = 40 (b_40 = %d), horizon L = 40"%b[40])
lo,hi=win(40); assert lo<=a[40]<=hi and lo==77401327 and hi==88458658
allh,ruinh=run(lo,hi,b[40],40)
N=2**40-survivors(40,b[40]); rho=Fr(N,2**40)
print("   window [%d, %d], |I| = %d; exact ruin density rho = N_{40,20}/2^40 = %d/2^40 = %.4e"%(lo,hi,hi-lo+1,N,float(rho)))
print("   depth(a_40) = %d; integers of depth exactly 40 in the window: %d"%(depth(a[40]),allh.get(40,0)))
print("   %3s %10s %10s %8s %12s %12s"%("k","|P_k&I|","|I|(2/3)^k","R_k","base1=|P_k&I|rho","base2=|I|(2/3)^k rho"))
for k in range(0,17):
    p=tail(allh,k); r=tail(ruinh,k)
    print("   %3d %10d %10.1f %8d %12.3f %12.3f"%(k,p,(hi-lo+1)*(2/3)**k,r,float(p*rho),float((hi-lo+1)*Fr(2,3)**k*rho)))
print("   ruin candidates by exact depth:",dict(sorted(ruinh.items())),"=> K(40) at L=40 is exactly",K_of(ruinh))
print("   005-A values (depth>=4,8,12,16: 2184164/36, 431440/4, 85223/1, 16834/0):",[(tail(allh,k),tail(ruinh,k)) for k in (4,8,12,16)])
print("\n== 2. Same window, other horizons")
for L in (21,30,40,60,100):
    ah,rh=run(lo,hi,b[40],L); NL=2**L-survivors(L,b[40])
    print("   L=%3d: ruin candidates %8d (|I|rho = %10.2f), K(40) = %2d, heuristic depth ln(|I|rho)/ln1.5 = %5.2f"%(L,sum(rh.values()),(hi-lo+1)*NL/2**L,K_of(rh),math.log((hi-lo+1)*NL/2**L)/math.log(1.5)))
print("\n== 3. Neighbouring windows of the same length, same B = 20, L = 40 (not orbit windows; location test)")
W=hi-lo+1
for t in (-3,-2,-1,1,2,3):
    ah,rh=run(lo+t*W,hi+t*W,b[40],40)
    print("   shift %+d window: ruin candidates %4d, K = %2d, R_12 = %d"%(t,sum(rh.values()),K_of(rh),tail(rh,12)))
print("\n== 4. K(n) along the orbit, n = 20..40")
print("   %3s %4s %9s | %6s %6s %6s | %6s %6s | %7s %7s"%("n","b_n","|I_n|","Kfast","K(40)","K(80)","h(40)","h(80)","inherit","0.41n"))
for n in range(20,41):
    lo_n,hi_n=win(n); B=b[n]; I=hi_n-lo_n+1
    _,rf=run(lo_n,hi_n,B,B+1); _,r40=run(lo_n,hi_n,B,40)
    r80=run(lo_n,hi_n,B,80)[1] if n%4==0 else None
    h=lambda L: math.log(max(I*(2**L-survivors(L,B))/2**L,1e-300))/math.log(1.5)
    k_inh=next(k for k in range(n+1) if math.log2(I/1.5**k+2) < k)
    print("   %3d %4d %9d | %6d %6d %6s | %6.2f %6s | %7d %7.1f"%(n,B,I,K_of(rf),K_of(r40),(K_of(r80) if r80 is not None else "-"),h(40),("%.2f"%h(80) if r80 is not None else "-"),k_inh,0.41*n))
print("\n== 5. Fastest bankruptcy family (L = b_n + 1): candidates y = 1 mod 2^(b_n+1) in I_n, n = 20..%d"%NMAX)
viol_lb=0; rows=[]; ok_id=True
for n in range(20,NMAX+1):
    lo_n,hi_n=win(n); B=b[n]; m=2**(B+1)
    assert v2(a[n]-1)<=B if a[n]%2 else True          # the actual orbit point is not a candidate (survival so far)
    y0=lo_n+((1-lo_n)%m); ys=list(range(y0,hi_n+1,m)); J=len(ys)
    ds=[depth(y) for y in ys]; Kf=1+max(ds) if ds else 0
    lb=(int(math.log(J,3)+1e-12)+1) if J>=1 else 0
    viol_lb += (Kf<lb)
    for k in range(1,8):                               # exact identity R_k = 2^k floor(J/3^k) + eps, 0<=eps<=min(J mod 3^k, 2^k)
        R=sum(d>=k for d in ds); e=R-2**k*(J//3**k); ok_id &= (0<=e<=min(J%3**k,2**k))
    rows.append((n,B,J,Kf,lb,math.log(J,1.5)+1 if J else 0))
print("   lower bound K_fast >= floor(log3 J)+1 violated: %d times; block identity R_k = 2^k floor(J/3^k)+eps holds (k<=7): %s"%(viol_lb,ok_id))
for (n,B,J,Kf,lb,hh) in rows:
    if n in (20,30,40,50,60,80,100,120,140,160,180,200): print("   n=%3d b=%3d J=%5d  K_fast=%2d  lower bound=%2d  heuristic log1.5(J)+1=%5.1f"%(n,B,J,Kf,lb,hh))
Ks=[r[3] for r in rows]; print("   K_fast range over n=20..%d: %d..%d; first n with K_fast > 5: %s; max K_fast/n: %.3f at n=%d"%(NMAX,min(Ks),max(Ks),next((r[0] for r in rows if r[3]>5),None),max(r[3]/r[0] for r in rows),max(rows,key=lambda r:r[3]/r[0])[0]))
