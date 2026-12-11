"""Targeted synthetic tests for scl003r1_evaluate.py (offline, no market data).

Usage: python3.12 test_scl003r1.py OBSERVER_PY EVALUATOR_PY VERIFIER_V4_PY TEST_V4_PY WORKDIR
"""
import copy, json, subprocess, sys
from decimal import Decimal as D
from pathlib import Path

OBS, EV, VER, T4, WD = sys.argv[1:6]
WD = Path(WD); WD.mkdir(parents=True, exist_ok=True)
results = []
def check(name, cond): results.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name)

def iso(t): return f"2030-01-01T00:{int(t)//60:02d}:{int(t)%60:02d}.{int(round((t%1)*1e6)):06d}+00:00"
def write(path, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for r in rows: f.write(json.dumps(r) + "\n")
def run(disp, extra=(), name="x"):
    p = WD / f"{name}.txt"; write(p, disp)
    out = subprocess.run([sys.executable, EV, str(p), *extra], check=True, capture_output=True, text=True).stdout
    return json.loads(out)

def crafted(dF=D("0.15"), mv=D("-0.10"), rise=D("0.05"), drop=()):
    rows = []
    for t in range(0, 201):
        if t in drop: continue
        bid = D("100.00") + (rise if t >= 95 else 0); ask = bid + D("0.01")
        F = {90: D("-0.60"), 100: D("-0.60") + dF}.get(t, D("-0.90"))
        m = mv if t == 100 else D("0")
        rows.append({"received": iso(t + 0.5), "status": [], "bid": str(bid), "ask": str(ask),
                     "flow_60s": str(F), "move_60s_pct": str(m)})
    rows.append({"received": iso(200.9), "status": ["timeout"], "bid": None, "ask": None,
                 "flow_60s": None, "move_60s_pct": None})
    return rows

r = run(crafted(), name="c1")
U, A, B, C = r["universe"], r["arms"]["A"], r["arms"]["B"], r["arms"]["C"]
check("T1 one qualifying assessment exactly at thresholds (dF = +0.15, move = -0.10): A.n = B.n = 1",
      A["gross"]["n"] == 1 and B["gross"]["n"] == 1)
check("T1 evaluable universe = 128 (t = 10..137)", U["evaluable"] == 128)
check("T1 condition counts dec = 1, Fprev = 128, dF = 2, up = 10",
      (U["dec"], U["Fprev"], U["dF"], U["up"]) == (1, 128, 2, 10))
g = (D("100.05") / D("100.06") - 1)   # entry ask at t=103, exit bid at t=163
check("T1 gross return = exit bid / entry ask - 1", A["gross"]["mean_pct"] == str((100 * g).quantize(D("0.00001"))))
n25 = (1 + g) * (1 - D("0.0025")) / (1 + D("0.0025")) - 1
check("T4 net at 0.25%/side = (1+R)(1-f)/(1+f) - 1", A["net025"]["mean_pct"] == str((100 * n25).quantize(D("0.00001"))))
check("T4 net000 equals gross", A["net000"] == A["gross"])
check("T1 arm C covers the evaluable universe; A, B subsets", C["gross"]["n"] == 128)

check("T2 dF = 0.1499 below threshold: A.n = 0, B unaffected",
      (lambda q: q["arms"]["A"]["gross"]["n"] == 0 and q["arms"]["B"]["gross"]["n"] == 1)(run(crafted(dF=D("0.1499")), name="c2")))
check("T2 move = -0.0999 above threshold: A.n = B.n = 0",
      (lambda q: q["arms"]["A"]["gross"]["n"] == 0 and q["arms"]["B"]["gross"]["n"] == 0)(run(crafted(mv=D("-0.0999")), name="c3")))
check("T2 midprice unchanged (not strictly positive): A.n = B.n = 0",
      (lambda q: q["arms"]["A"]["gross"]["n"] == 0 and q["arms"]["B"]["gross"]["n"] == 0)(run(crafted(rise=D("0")), name="c4")))
q = run(crafted(drop=(163, 164, 165)), name="c5")
check("T3 exit row beyond 2 s tolerance: qualifying assessment not evaluable", q["arms"]["A"]["gross"]["n"] == 0)

cl = WD / "claims.json"
json.dump({"A.n": 1, "evaluable": 128, "A.gross.mean_pct": str((100 * g).quantize(D("0.001")))}, open(cl, "w"))
check("T5 correct claims: ALL MATCH (precision as written)", run(crafted(), ["--claims", str(cl)], "c6")["claims_verdict"] == "ALL MATCH")
json.dump({"A.n": 2, "C.wins": 0}, open(cl, "w"))
q = run(crafted(), ["--claims", str(cl)], "c7")
check("T5 wrong claim detected", q["claims_check"]["A.n"] == "MISMATCH" and q["claims_verdict"] != "ALL MATCH")

# T6/T7: synthetic observer tape; cross-check against verifier v4's evaluation
src = open(T4).read().split("results = []")[0]
ns = {"__name__": "gen"}; sys.argv = ["x", OBS, VER, str(WD / "tape")]
exec(src, ns)
d, der, disp = ns["observe"]("clean", ns["tape"]())
out = subprocess.run([sys.executable, VER, str(d / "raw.jsonl"), str(d / "derived.jsonl"), str(d / "display.txt"),
                      "--detail", "--capture-window", ns["iso"](0.05)[:19], ns["iso"](200.5)[:19]],
                     check=True, capture_output=True, text=True).stdout
vcanon = json.loads(out.split("do not publish ---", 1)[1])["evaluation_canonical_observer_values"]
q = run(disp, ["--derived", str(d / "derived.jsonl")], "s1")
u, Cs = q["universe"], q["arms"]["C"]["gross"]
mine = (f"display={u['records']};valid={u['valid']};evaluable={u['evaluable']};dec={u['dec']};Fprev={u['Fprev']};"
        f"dF={u['dF']};up={u['up']};all4={q['arms']['A']['gross']['n']};armB={q['arms']['B']['gross']['n']};"
        f"wins={Cs.get('wins', 0)};mean_gross_pct={Cs.get('mean_pct', 'none')}")
check("T6 synthetic observer tape: evaluation equals verifier v4 (separately written)", mine == vcanon)
check("T7 integrity: exact display reconstruction, monotone, terminal event, no faults",
      q["integrity"]["display_exact_reconstruction"] and q["integrity"]["display_monotone"]
      and q["integrity"]["terminal_event"] and q["integrity"]["fault_statuses"] == 0)
q = run(disp[:50] + disp[51:], ["--derived", str(d / "derived.jsonl")], "s2")
check("T7 omitted display row detected", not q["integrity"]["display_exact_reconstruction"])

print(f"{sum(results)}/{len(results)} checks passed")
sys.exit(0 if all(results) else 1)
