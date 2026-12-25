"""Reliability of a difference F - H, equal variances: ((rF + rH)/2 - rHF) / (1 - rHF). Published correlations only; no market data."""
import random, statistics as s
rel = lambda r, c: (r - c)/(1 - c)
for r in (.67, .75, .85, .90, .95):
    print(f"score reliability {r:.2f} | gap reliability at headline/full correlation 0.53: {rel(r,.53):.2f}   0.40: {rel(r,.40):.2f}   0.65: {rel(r,.65):.2f}")
print("score reliability needed for a gap reliability of 0.70 at 0.53:", round(.7*(1-.53)+.53, 2))
# simulation check at r=.67, c=.53
random.seed(1); N = 200000; r, c = .67, .53; g = random.gauss; a = []; b = []
for _ in range(N):
    z = g(0, c**.5); h = z+g(0,(r-c)**.5); f = z+g(0,(r-c)**.5)
    m = lambda: (f+g(0,(1-r)**.5))-(h+g(0,(1-r)**.5)); a.append(m()); b.append(m())
print("simulated agreement of two models' gaps:", round(s.correlation(a, b), 2))
