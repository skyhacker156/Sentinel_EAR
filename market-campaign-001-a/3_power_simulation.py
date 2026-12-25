"""Synthetic planning arithmetic only. No market data. Needs numpy."""
import numpy as np
rng = np.random.default_rng(20261225)
SD = 9.67*np.sqrt(np.pi/2)            # bp; from Version D planning mean |C|
n = int(4.2*(2246-249)); h = n//2     # pilot failure count per session x 2016-2023 sessions
L, F, DE = .5, .3, 1.2                # log-SD of volatility, log forecast error, SE inflation (assumed)

def run(mult, a, b, R=1500):
    s = mult/SD; out = []
    for _ in range(R):
        sig = np.exp(rng.normal(0, L, n)); sig *= SD/np.sqrt(np.mean(sig**2))
        f = sig*np.exp(rng.normal(0, F, n))
        g = s*SD*(sig/SD)**a + sig*rng.standard_t(5, n)/np.sqrt(5/3)
        net = (g - (sig/SD)**b)[h:]
        t0 = g.mean()/(g.std()/np.sqrt(n)*DE)
        m = f[h:] > np.quantile(f[:h], 2/3); A, B = net[m], net[~m]
        ta = A.mean()/(A.std()/np.sqrt(len(A))*DE)
        d = (A.mean()-B.mean())/(np.sqrt(A.var()/len(A)+B.var()/len(B))*DE)
        z = g/f; X = np.log(f); X = (X-X.mean())/X.std(); u = z-z.mean(); k = (u*X).mean()
        se = np.sqrt(np.mean(((u-k*X)*X)**2)/n)*DE
        out.append((t0 > 2.24, ta > 2.24, d > 2.24, abs(k/se) > 2.24, A.mean(), B.mean()))
    return np.mean(out, 0)

print("n", n, "SD", round(SD, 2))
print("edge/cost a b | P(gross) P(filter net>0) P(high>rest) P(slope!=0) | net high, net rest")
for mult in (0, .5, 1, 1.5, 2):
    for a, b in ((1, 0), (1, 2/3), (1, 1), (1.5, 2/3)):
        print(mult, a, round(b, 2), np.round(run(mult, a, b), 2))
for sr in (1.0, .5):
    print("Sharpe", sr, "years to t>=2.24 at 80% power", round(((2.24+.8416)/sr)**2, 1))
print("Nagel industry slope, bp/day at VIX 20/30/40", [round(7*(v/np.sqrt(250)-1.4), 1) for v in (20, 30, 40)])
