"""MARKET-15M-001-A planning arithmetic. Closed forms and already-published Sentinel aggregates only.
Reads no market data and opens no connection. Standard library, Python 3.8+."""
import math

def rt_cost_bp(fee_bp, spread_bp):
    """Mid-to-mid move needed to break even: buy at ask, sell at bid, fee taken from the asset received on each leg."""
    f, h = fee_bp / 1e4, spread_bp / 2e4
    return 1e4 * ((1 + h) / ((1 - h) * (1 - f) ** 2) - 1)

def p_rise_exceeds(x, s):
    """Driftless Brownian motion, st. dev. s over the holding time: P(best low-then-high rise > x). Same law as sup|W|."""
    if x <= 0: return 1.0
    return 1 - 4 / math.pi * sum((-1) ** k / (2 * k + 1) * math.exp(-((2 * k + 1) * math.pi * s / x) ** 2 / 8) for k in range(200))

MIN_YEAR = 525600
sd = lambda vol, minutes: 1e4 * vol * math.sqrt(minutes / MIN_YEAR)      # bp
MEANABS, MEANRISE = math.sqrt(2 / math.pi), math.sqrt(math.pi / 2)
BTC_SPREAD = 2.67521448                                                    # HFX-001 / Agora Attempt 06, median
C = {"Alpaca taker 25/25": rt_cost_bp(25, BTC_SPREAD), "Alpaca maker 15/15 (fill not assured)": rt_cost_bp(15, 0),
     "2 bp per side": rt_cost_bp(2, BTC_SPREAD), "zero fee": rt_cost_bp(0, BTC_SPREAD)}
if __name__ == "__main__":
    print("Round-trip cost, bp:", {k: round(v, 2) for k, v in C.items()}, "| fees only at 25:", round(rt_cost_bp(25, 0), 2))
    m1h, top1h = 28.12, 109.36                                             # HFX-001 published means, 1 h, bp
    print("BTC, square-root-of-time scaling of HFX-001: mean |15m move| %.2f bp; largest tenth %.2f bp; implied annual vol %.1f%%"
          % (m1h / 2, top1h / 2, m1h / MEANABS / 1e4 * math.sqrt(8760) * 100))
    for k, c in C.items():
        print("  %-38s accuracy to break even: all windows %.0f%%, largest tenth %.0f%%" % (k, 50 * (1 + c / (m1h / 2)), 50 * (1 + c / (top1h / 2))))
    c = C["Alpaca taker 25/25"]; s15 = m1h / 2 / MEANABS
    print("  BTC-like, %.1f bp sd: mean best hindsight rise %.1f bp; share of windows above cost %.2f%%" % (s15, MEANRISE * s15, 100 * p_rise_exceeds(c, s15)))
    print("\nvol | sd15 | mean|move| | mean best rise | P(best rise>cost) at delay 0,1,3,5,10 | break-even accuracy | same at 2 bp per side")
    for v in (.33, .45, .60, .80, 1.0, 1.5):
        s = sd(v, 15); m = MEANABS * s
        print("%4.0f%% | %5.1f | %5.1f | %5.1f | %s | %.0f%% | %.0f%%" % (100 * v, s, m, MEANRISE * s,
              ", ".join("%.1f%%" % (100 * p_rise_exceeds(c, sd(v, 15 - d))) for d in (0, 1, 3, 5, 10)), 50 * (1 + c / m), 50 * (1 + C["2 bp per side"] / m)))
    print("\nAnnual vol needed for a given break-even accuracy at Alpaca taker cost, holding 15 min:")
    for p in (1.0, .9, .8, .7, .6):
        m = c / (2 * p - 1); print("  %.0f%% -> mean |move| %.0f bp, vol %.0f%%" % (100 * p, m, m / MEANABS / 1e4 * math.sqrt(MIN_YEAR / 15) * 100))
    rows = 1041783 / 2000 / 240
    print("\nBudget: BTC quote rows per second (Attempt 06) %.2f; per 970 s window %.0f; bars 4 x 525,600 = %d rows, %d pages of 10,000"
          % (rows, rows * 970, 4 * 525600, math.ceil(4 * 525600 / 10000)))
    print("Attempt 06 pace: %.3f s per request; 2,200 requests = %.0f min" % (909.625 / 2380, 2200 * 909.625 / 2380 / 60))
    # checks
    assert abs(p_rise_exceeds(1e-9, 1) - 1) < 1e-6 and abs(p_rise_exceeds(2.5, 1) - 4 * 0.5 * math.erfc(2.5 / math.sqrt(2))) < 1e-3
    grid = [i / 1000 for i in range(1, 12000)]; assert abs(sum(p_rise_exceeds(x, 1) for x in grid) / 1000 - MEANRISE) < 2e-3
