"""Structural size arithmetic from public fund assets and share volume. No return data, no broker API."""
import random
k = lambda L: L*L - L
# (1) identity: exposure trade = A*(L^2-L)*r + L*F, F = net creations struck at the close
random.seed(1)
for _ in range(10000):
    A, L, r, F = random.uniform(1, 1e3), random.choice([-2, -1, 1.25, 2, 3]), random.uniform(-.3, .3), random.uniform(-50, 50)
    direct = L*(A*(1+L*r)+F) - L*A*(1+r)
    assert abs(direct - (A*k(L)*r + L*F)) < 1e-8
print("identity: 10,000 random cases agree")
# (2) funds: (leverage, $m), snowball-analytics December 2026; ADV = average shares x price, see 1_ASSESSMENT.md
funds = {
 "MSTR": ([(2,203.81),(2,104.97),(2,3.86),(2,.24),(-2,86.2),(-2,27.68)], 25.22e6*61.51),
 "OKLO": ([(2,29.96),(2,.12)], 10.848711e6*20.42),
 "TSLA": ([(2,3340),(2,143.55),(2,71.36),(2,43.1),(1.25,10.46),(2,3.41),(2,.35),(-2,76.8),(-1,38.21),(-2,21.81),(-2,15.54)], 14.03e6/(1-.6168)*393.39),
 "IONQ": ([(2,64.73),(2,38.39),(-2,4.77)], 29.6e6*36.72),
 "NVDA": ([(2,1900),(2,324.2),(2,254.56),(2,36.21),(2,5.52),(2,.6),(-2,48.31),(-1,25.34),(-2,15.84),(-1.5,11.45)], 174.504547e6*135.15),
 "SMCI": ([(2,78.94),(2,21.26),(2,.23),(-2,2.49)], 37.987104e6*27.68),
 "SNDK": ([(2,462.29),(2,53.56),(2,32.99),(2,2.35),(-2,119.63)], 117.852406e6*85.57),
 "MU":   ([(2,1220),(2,192.89),(2,4.84),(2,.69),(-1,35.77),(-2,6.91)], 40.137445e6*767.57),
}
ADVK = 4.3/.36                      # KRW tn; from the paper's 5 June example
gK = (4.3/.099)/ADVK                # SK Hynix K/ADV that day
print(f"SK Hynix 5 June 2026: K {4.3/.099:.1f}tn, ADV {ADVK:.1f}tn, K/ADV {gK:.2f}")
est = {"daily Amihud":2.023,"square-root law":.343,"tape mid-session to close":.199,"tape pre-close to close (paper's choice)":1.252}
lam = {n: .01/(v/ADVK) for n, v in est.items()}
print("impact per unit of ADV:", {n: round(x,3) for n, x in lam.items()})
print("stock  K $m   ADV $bn  K/ADV  5% move: %ADV, %of close@10%, @17%   % of Korea   gain range")
for s, (f, adv) in sorted(funds.items(), key=lambda q: -sum(k(L)*a for L, a in q[1][0])/q[1][1]):
    K = sum(k(L)*a for L, a in f); g = K*1e6/adv
    print(f"{s:5} {K:6.0f} {adv/1e9:7.2f} {g:7.2f} {5*g:9.1f}% {50*g:9.0f}% {5*g/.17:7.0f}% {100*g/gK:11.0f}% {min(lam.values())*g:9.2f}-{max(lam.values())*g:.2f} (paper's choice {lam['tape pre-close to close (paper'+chr(39)+'s choice)']*g:.2f})")
f = funds["MSTR"][0]; print("MSTR inverse share of K", round(sum(k(L)*a for L,a in f if L<0)/sum(k(L)*a for L,a in f),2))
print("past MSTR peak K/ADV 1.72 -> % of Korea", round(100*1.72/gK))
print("Micron via SOXL+SOXS, $m", round((15000*6+1400*12)*.0795), "but responds to the index return")
print("own-return part of that, $m", round((15000*6+1400*12)*.0795**2))
