"""Run after growth.cpp, from the same directory."""
import csv
from collections import defaultdict
from math import log1p

groups = defaultdict(list)
with open("grid.csv", newline="") as src:
    for row in csv.DictReader(src):
        r = {k: float(v) for k, v in row.items()}
        groups[r["p"], r["b"], r["c"], int(r["n"])].append(r)
assert len(groups) == 420 and all(len(v) == 12 for v in groups.values())

with open("preservation.csv", "w", newline="") as dest:
    out = csv.writer(dest, lineterminator="\n")
    out.writerow("p,b,c,n,downside_pp,f,worst_g,worst_hit75".split(","))
    for p,b,c,n in sorted(groups):
        for delta in (0,5):
            if delta and p == .35:
                continue
            rows = groups[p,b,c,n] + groups[round(p-delta/100,2),b,c,n]
            choices = []
            for f in sorted({r['f'] for r in rows}):
                subset = [r for r in rows if r['f']==f]
                g = min(r['g'] for r in subset)
                hit = max(r['hit75'] for r in subset)
                if g>0 and hit<=.1:
                    choices.append((g,-f,hit))
            if choices:
                g,negf,hit = max(choices)
                out.writerow([p,b,c,n,delta,-negf,g,hit])
            else:
                out.writerow([p,b,c,n,delta,'NONE','',''])

with open("reversals.csv", "w", newline="") as dest:
    out = csv.writer(dest, lineterminator="\n")
    out.writerow("p,b,c,f_peak_unconstrained,f_zero".split(","))
    for p,b,c,n in sorted(groups):
        if n != 100:
            continue
        a,h = b-c,1+c
        def growth(f):
            return p*log1p(f*a)+(1-p)*log1p(-f*h)
        lo,hi = .0025,.1
        if growth(lo)>0 and growth(hi)<0:
            for _ in range(55):
                mid = (lo+hi)/2
                if growth(mid)>0:
                    lo = mid
                else:
                    hi = mid
            out.writerow([p,b,c,format((p*(1+b)-h)/(a*h),'.12g'),format(hi,'.12g')])
