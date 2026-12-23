"""MARKET-COUNTERPOSITION-001-A planning arithmetic. NO MARKET DATA.
A driftless random walk with an ASSUMED constant volatility is used only to size the test:
how often would breakouts and failures occur, how much time is left, how small an edge could be seen,
and how large the "reversal" looks if it is measured from the wrong moment. It is not a backtest."""
import numpy as np
SEED, SESS, BARS, SUB = 20261222, 2745, 390, 12      # ~sessions 2016-01-04..2026-11-30 (assumed count)
SIG = 4.05                                            # bp per minute (assumed: about 0.8% a session)
LOOK, CHECK, LAG, DEAD, LAST = 30, 5, 1, 15, 374      # frozen rule parameters (minutes; last signal bar)
rng = np.random.default_rng(SEED)
steps = rng.normal(0, SIG/np.sqrt(SUB), (SESS, BARS, SUB)).astype(np.float32)
path = np.cumsum(steps.reshape(SESS, -1), axis=1).reshape(SESS, BARS, SUB)
close = path[:, :, -1]
opn = np.concatenate([np.zeros((SESS, 1), np.float32), close[:, :-1]], axis=1)
high = np.maximum(path.max(2), opn); low = np.minimum(path.min(2), opn)
rows = []
for s in range(SESS):
    c, o, h, l = close[s], opn[s], high[s], low[s]
    k = LOOK
    while k <= LAST:
        up, dn = h[k-LOOK:k].max(), l[k-LOOK:k].min()
        d = 1 if c[k] > up else (-1 if c[k] < dn else 0)
        if d == 0: k += 1; continue
        lvl = up if d == 1 else dn
        fail = d*(c[k+CHECK]-lvl) < 0                          # close back inside the old range at minute 5
        a, x = o[k+LAG+1], c[k+DEAD]                           # arms A/B: one spare minute; exit at the deadline
        e = o[k+CHECK+LAG+1]                                   # delayed entry (one spare minute)
        win = slice(k+CHECK+LAG+1, k+DEAD+1)
        # adverse excursion of the REVERSAL position (direction -d) after entry
        mae = (h[win].max()-e) if d == 1 else (e-l[win].min())
        ext = h[k:k+CHECK+1].max() if d == 1 else l[k:k+CHECK+1].min()
        rows.append((s, d, fail, -d*(x-a), -d*(x-e), -d*(x-c[k]), -d*(x-ext), mae))
        k += DEAD + 1                                          # no new signal until the window has closed
R = np.array(rows, dtype=float); s, d, F = R[:,0].astype(int), R[:,1], R[:,2].astype(bool)
def cl(y, days):                                              # mean and day-clustered SE
    g = np.bincount(days, y-y.mean(), SESS); return y.mean(), np.sqrt((g**2).sum())/len(y)
n, nF = len(R), F.sum()
print("breakouts %d = %.2f/session; failures %d = %.1f%% of breakouts = %.2f/session" % (n, n/SESS, nF, 100*nF/n, nF/SESS))
print("minutes held after a confirmed failure:", DEAD-CHECK-LAG, "of", DEAD)
m, se = cl(R[F,4], s[F]); sd = R[F,4].std()
print("C gross %.2f bp (truth 0), sd %.1f, clustered SE %.3f, mean |move| %.2f" % (m, sd, se, abs(R[F,4]).mean()))
print("ILLUSION on the same events: measured from the signal close %.2f bp, from the extreme %.2f bp" % (R[F,5].mean(), R[F,6].mean()))
am = abs(R[F,4]).mean(); a0 = abs(R[:,3]).mean()
print("mean |move| immediate entry %.2f, after confirmation %.2f, kept %.0f%%" % (a0, am, 100*am/a0))
print("minute 15 accuracy measured at entry, C: %.1f%%" % (100*(R[F,4]>0).mean()))
for c in (0.6, 1.0, 2.0): print("cost %.1f bp: break-even accuracy, immediate %.1f%%, after confirmation %.1f%%" % (c, 50*(1+c/a0), 50*(1+c/am)))
q = np.percentile(R[F,7], [50, 95, 99]); print("adverse excursion bp median/95/99: %.1f %.1f %.1f = $%.2f $%.2f $%.2f on $3000" % (*q, *(q*0.3)))
diff_se = np.hypot(cl(R[F,4], s[F])[1], cl(R[~F,4], s[~F])[1]); print("SE of failure-minus-hold contrast %.3f" % diff_se)
z = 2.24
for infl in (1.0, 1.5):
    S = se*infl; D_ = diff_se*infl
    print("sd x%.1f: detectable NET edge at 80%% power %.2f bp (gross %.2f at 1.0 cost); contrast %.2f; 95%% half-width %.2f" % (infl, (z+.8416)*S, 1.0+(z+.8416)*S, (z+.8416)*D_, 1.96*S))
    for yr in (1, 2, 5): print("   prospective %d yr: events %d, detectable net %.2f bp" % (yr, 250*yr*nF/SESS, (z+.8416)*S*np.sqrt(SESS/(250*yr))))
for net in (0.25, 0.5, 1.0, 2.0): print("net %.2f bp -> $%.3f a trade, $%.0f a year at all %.2f trades/session" % (net, net*.3, net*.3*250*nF/SESS, nF/SESS), "| one trade a day max: $%.0f" % (net*.3*250*np.mean(np.bincount(s[F], minlength=SESS)>0)))
for c in (0.6, 1.0, 2.0): print("HFX-001 ratio, cost / mean |move| after confirmation, cost %.1f: %.3f" % (c, c/am))
o1 = int(SESS*.95*nF/n)
print("opening-range alternative: about %d failures, detectable net %.2f bp (same sd), %.2f (sd x1.5)" % (o1, (z+.8416)*sd/np.sqrt(o1), 1.5*(z+.8416)*sd/np.sqrt(o1)))
print("a -2.7%% autocorrelation on a 1-sd and 2-sd 15-minute move: %.2f, %.2f bp" % (.027*SIG*15**.5, 2*.027*SIG*15**.5))
# acquisition arithmetic
mon = 131; print("SPY bars, monthly chunks: worst rows/month", 23*960, "pages <=", int(np.ceil(23*960/10000)), "requests <=", mon*int(np.ceil(23*960/10000)), "rows<=", SESS*960, "MB<=%.0f" % (SESS*960*111/1e6), "RTH rows", SESS*390)
# published MNQ pierce-and-return figures, converted
for lv in (11000, 24000): print("MNQ %d: 2.0 pt cost=%.2f bp; 0.20 pt=%.2f bp; 0.80 pt=%.2f bp" % (lv, 2/lv*1e4, .2/lv*1e4, .8/lv*1e4))
