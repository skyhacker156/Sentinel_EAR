"""MARKET-15M-001-B cost arithmetic. Inputs are published figures read from documents (see the assessment) plus labelled
assumptions. Reads no market data and opens no connection. Standard library, Python 3.8+."""
import math

SESSION_MIN = 252 * 390                       # US regular-session minutes per year
A = math.sqrt(2 / math.pi)                    # mean |x| of a normal with unit st. dev.
cent = lambda x: math.ceil(x * 100 - 1e-9) / 100

def move(vol):
    """Average absolute 15-minute move, bp. High: all implied variance falls in the session.
    Low (assumption): 65% of variance in the session, and realized volatility 20% below implied."""
    hi = A * vol * math.sqrt(15 / SESSION_MIN) * 1e4
    return hi * math.sqrt(.65) * .8, hi

SPX, VIX, NDX, VXN = 7349.09, .170, 27897.92, .2272          # closes, 21 Dec 2026
spx, ndx, btc = move(VIX), move(VXN), (28.12 / 2, 28.12 / 2)  # BTC: HFX-001 1 h average halved, all hours
tq = tuple(3 * x for x in ndx)

def shares(price, spread, cash=3000.0):
    """Whole shares bought and sold once at a zero-commission broker. spread in dollars. Returns notional and cost, bp."""
    n = int(cash / price); notional = n * price
    fees = cent(notional * 20.60e-6) + cent(n * .000195) + 2 * cent(n * 1e-6)      # SEC, TAF, CAT (each rounded up)
    return notional, 1e4 * (n * spread + fees) / notional

def fut(notional, tick, ticks, fee_rt):
    return notional, 1e4 * (tick * ticks + fee_rt) / notional

rows = []
def add(name, mv, lo, hi):
    n, cl = lo; _, ch = hi
    rows.append((name, n, cl, ch, mv[0], mv[1], mv[0] / ch, mv[1] / cl, 50 * (1 + cl / mv[1]), 50 * (1 + ch / mv[0])))

# low = published median or one-tick spread; high = a stress case, not a measurement
add("SPY shares", spx, shares(731.48, .01), shares(731.48, .02))
add("TQQQ shares", tq, shares(54.19, .01), shares(54.19, .02))
add("IBIT shares", btc, shares(25.27, .01), shares(25.27, .02))
add("MNQ 1 contract", ndx, fut(2 * NDX, .50, 1, 1.88), fut(2 * NDX, .50, 4, 1.88))
add("MES 1 contract", spx, fut(5 * SPX, 1.25, 1, 1.88), fut(5 * SPX, 1.25, 2, 1.88))
add("BTC spot, Alpaca", btc, (3000, 52.88), (3000, 52.88))
add("BTC spot, Binance.US, fee only", btc, (3000, 4.0), (3000, 4.0))
print("%-31s %9s %11s %11s %11s %13s %8s" % ("", "notional", "cost bp", "move bp", "move/cost", "break-even %", "x $3,000"))
for r in rows:
    print("%-31s %9.0f %5.2f-%5.2f %5.1f-%5.1f %5.1f-%5.1f %6.1f-%5.1f %7.1f" % (r[:6] + r[6:10] + (r[1] / 3000,)))
for name, n, cl, ch, ml, mh, *_ in rows:
    print("  $ per trade, %-30s average move %6.2f-%6.2f, cost %5.2f-%5.2f" % (name, n * ml / 1e4, n * mh / 1e4, n * cl / 1e4, n * ch / 1e4))

print("\nIllustration only: net dollars per trade if direction were right 55% of the time (no Sentinel evidence supports 55%)")
for name, n, cl, ch, ml, mh, *_ in rows:
    print("  %-31s $%6.2f to $%5.2f" % (name, n * (.1 * ml - ch) / 1e4, n * (.1 * mh - cl) / 1e4))

print("\nSPY same-day at-the-money call, one contract, bought at the open (textbook approximation, delta 0.5)")
S = 731.48; prem = .4 * S * VIX * math.sqrt(1 / 252) * 100; decay = prem * (1 - math.sqrt(1 - 15 / 390))
fees = cent(.00329) + 2 * .02685 + 2 * .02 + cent(prem * 20.60e-6) + 2 * cent(100e-6)
for sp in (.01, .05):
    c = sp * 100 + fees; g = [.5 * S * 100 * m / 1e4 for m in spx]
    print("  spread %.0fc: cost $%.2f, decay in 15 min $%.2f, average gain or loss from the move $%.0f-%.0f, ratio %.1f-%.1f, break-even %.0f-%.0f%%"
          % (100 * sp, c, decay, g[0], g[1], g[0] / (c + decay), g[1] / (c + decay), 50 * (1 + (c + decay) / g[1]), 50 * (1 + (c + decay) / g[0])))
    print("    at 55%% accuracy: $%.2f to $%.2f" % (.1 * g[0] - c - decay, .1 * g[1] - c - decay))
print("  premium about $%.0f" % prem)
print("\nOne-day one-st.-dev. loss on $3,000: MNQ $%.0f (%.0f%%), MES $%.0f (%.0f%%), TQQQ $%.0f (%.0f%%), SPY $%.0f (%.0f%%)" % tuple(
    v for n, vol in ((2 * NDX, VXN), (5 * SPX, VIX), (2980, 3 * VXN), (2926, VIX)) for v in (n * vol / math.sqrt(252), n * vol / math.sqrt(252) / 30)))
print("E-nano notional: S&P $%.0f, Nasdaq $%.0f" % (.5 * SPX, .2 * NDX))
assert abs(rows[0][2] - 1e4 * (.04 + .07 + .01 + .02) / 2925.92) < .01
