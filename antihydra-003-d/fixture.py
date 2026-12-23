"""ANTIHYDRA-003-D small exact fixtures. Orbit of 8: 300 steps (tails truncated at 400 terms, error < (2/3)^100)."""
from fractions import Fraction as Fr
lam=Fr(2,3); EPS=lam**100
def T(a): return (3*a)//2
M=700; a=[8]
for _ in range(M): a.append(T(a[-1]))
w=[x%2 for x in a]
def tau_word(ws): 
    t=Fr(0)
    for e in reversed(ws): t = Fr(e,3) + lam*t
    return t
tau=[tau_word(w[n:n+400]) for n in range(301)]
N=300
print("I1 w_n = 3 tau_n - 2 tau_{n+1} (|err| < (2/3)^100), n<300:", all(abs(w[n]-(3*tau[n]-2*tau[n+1]))<EPS*3 for n in range(N)))
O=sum(w[:N]); S=sum(tau[:N]); b=2*N-3*O
print("I2 O_N = sum tau + 2(tau_0 - tau_N) at N=300:", abs(O-(S+2*(tau[0]-tau[N])))<EPS*N)
print("I3 b_N = 2N - 3 sum tau + 6(tau_N - tau_0) at N=300:", abs(b-(2*N-3*S+6*(tau[N]-tau[0])))<EPS*N, "| b_300 =",b)
fr=[1-t for t in tau]
E_=N-O; print("I4 E_N = sum frac(xi(3/2)^n) - 2(tau_0 - tau_N): ", abs(E_-(sum(fr[:N])-2*(tau[0]-tau[N])))<EPS*N, "| tau_0 = %.10f"%float(tau[0]))
# Lambda_N = b_N - 6 tau_N, increments 2 - 3 tau_N
bb=[0]
for e in w[:N]: bb.append(bb[-1]+(-1 if e else 2))
print("I5 Lambda_{n+1} - Lambda_n = 2 - 3 tau_n, n<300:", all(abs((bb[n+1]-6*tau[n+1])-(bb[n]-6*tau[n])-(2-3*tau[n]))<EPS*20 for n in range(N)))
print("I6 forced steps: tau>2/3 => odd, tau<1/3 => even, n<300:", all((tau[n]<=Fr(2,3) or w[n]==1) and (tau[n]>=Fr(1,3) or w[n]==0) for n in range(N)),
      "| free zone visits:", sum(Fr(1,3)<=tau[n]<=Fr(2,3) for n in range(N)))
# C1 sharp counterexample to "frac <= (2/3)^s  <=>  odd run >= s": word 1^{s-2} 0 1^L realised by an integer
s=6; L=24; pre=[1]*(s-2)+[0]+[1]*L; K=len(pre)
# find integer x>=2 with this parity prefix (bijection mod 2^K): brute residues via inverse formula 3^K x = 2^K y + c(u)
c=sum(e*2**j*3**(K-1-j) for j,e in enumerate(pre)); x=(c*pow(3,-K,2**K))%2**K
while x<2: x+=2**K
ax=[x]
for _ in range(500): ax.append(T(ax[-1]))
wx=[v%2 for v in ax]; tx=tau_word(wx[:450]); run=0
while wx[run]==1: run+=1
print("C1 integer x=%d: odd run %d, frac = 1 - tau = %.3e <= (2/3)^%d = %.3e: %s"%(x,run,float(1-tx),s,float(lam**s),(1-tx)<=lam**s))
# C2 tau_0(8) is also the real value of a halting digit sequence: expand tau_0 choosing odd only when forced
t0=tau_word(w[:700])                      # tau_0(8) to within (2/3)^700
x=t0; r=0; hit=None; dig=[]
for n in range(1,200):
    e = 1 if x>Fr(2,3) else 0
    dig.append(e); x=3*x/2-Fr(e,2); r+= -1 if e else 2
    if r<0: hit=n; break
print("C2 expansion of tau_0(8) with odd only when forced: first passage at step",hit,"| differs from 8's own word at step",next(i for i,(p,q) in enumerate(zip(dig,w)) if p!=q))
print("   its first",hit,"digits leave remainder in [0,1]:", 0<=x<=1, "(so some infinite continuation has real value exactly tau_0)")
