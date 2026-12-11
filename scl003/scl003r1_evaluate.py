"""SCL-003R1-V founder-local independent evaluation of the second SCL-003 recording.

Evaluates the FROZEN SCL-003 hypothesis, with FD-SCL-003C1 applied prospectively, on the
MOB-001 observer's displayed rows. Arms A/B/C, timing conventions and the four fee
scenarios are unchanged. The script was written separately from GPT's evaluation and
does not import mob001/observer.py. Python 3.12, standard library only, offline,
writes nothing.

ALL OUTPUT IS LOCAL ONLY. It is market-derived, and data-use permission is not
established (FD-SCL-003R1). Do not publish it.

  py -3.12 scl003r1_evaluate.py DISPLAY.txt [--derived DERIVED.jsonl] [--claims CLAIMS.json]

  DISPLAY.txt   the saved terminal output of the second capture (the rows evaluated)
  --derived     optional; checks that DISPLAY is the exact display of that capture
  --claims      optional local JSON of reported figures to check, for example
                {"evaluable": 0, "A.n": 0, "C.wins": 0, "C.gross.mean_pct": "-0.00000"}
                Keys: universe counts (records, valid, evaluable, dec, Fprev, dF, up),
                ARM.n, ARM.wins, and ARM.SCEN.STAT_pct, where ARM is A/B/C, SCEN is
                gross/net005/net015/net025 and STAT is mean/median/min/max. Decimal claims
                are compared at the precision written.

Scope and limits:
 - Measurements are the observer's (bid, ask, flow_60s, move_60s_pct). The SCL-003C3-V
   criteria C3 and C4 remain unresolved, so these results inherit that uncertainty.
 - Overlapping 60 s holds are not independent. "nonoverlap_windows" is a descriptive
   count only. No statistical inference is made.
 - Gross returns are not executable profits. Fees are illustrative.
"""
import hashlib, json, sys, bisect
from datetime import datetime
from decimal import Decimal as D, getcontext, ROUND_HALF_EVEN

getcontext().prec = 40
# Frozen SCL-003 parameters (unchanged)
TH_DEC, TH_FPREV, TH_DF = D("-0.10"), D("-0.40"), D("0.15")
LOOK, REACT, HOLD, TOL = 10, 3, 60, 2.0
FEES = {"gross": None, "net000": D("0"), "net005": D("0.0005"), "net015": D("0.0015"), "net025": D("0.0025")}
DELTA_F = "flow_60s(t) - flow_60s(t-10s) [FD-SCL-003C1, prospective clarification, not preregistration]"
TERMINAL = ("timeout", "bounded stop")

def ts(s): return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()

def rows_of(path):
    head = open(path, "rb").read(2)
    enc = "utf-16" if head in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"
    out = []
    with open(path, encoding=enc) as f:
        for line in f:
            line = line.strip()
            if line.startswith("{"):
                r = json.loads(line)
                if "received" in r: out.append(r)
    return out

def sha256(path):
    h = hashlib.sha256(); h.update(open(path, "rb").read()); return h.hexdigest()

def pct(x): return (100 * x).quantize(D("0.00001"), ROUND_HALF_EVEN)

def stats(vals):
    if not vals: return {"n": 0}
    v = sorted(vals); n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    return {"n": n, "wins": sum(x > 0 for x in v), "losses": sum(x < 0 for x in v),
            "mean_pct": str(pct(sum(v) / n)), "median_pct": str(pct(med)),
            "min_pct": str(pct(v[0])), "max_pct": str(pct(v[-1]))}

def evaluate(disp):
    num = lambda x: D(x) if x is not None else None
    valid = [dict(t=ts(r["received"]), bid=num(r["bid"]), ask=num(r["ask"]),
                  F=num(r.get("flow_60s")), mv=num(r.get("move_60s_pct")))
             for r in disp if r.get("status") == [] and r.get("bid") is not None and r.get("ask") is not None]
    T = [r["t"] for r in valid]
    def before(t):
        i = bisect.bisect_right(T, t) - 1
        return valid[i] if i >= 0 and t - T[i] <= TOL else None
    def after(t):
        i = bisect.bisect_left(T, t)
        return valid[i] if i < len(T) and T[i] - t <= TOL else None
    U = dict(records=len(disp), valid=len(valid), evaluable=0, dec=0, Fprev=0, dF=0, up=0)
    arms = {"A": [], "B": [], "C": []}; maxdF = None
    for r in valid:
        if r["F"] is None or r["mv"] is None: continue
        p = before(r["t"] - LOOK)
        if p is None or p["F"] is None: continue
        e = after(r["t"] + REACT); x = after(e["t"] + HOLD) if e else None
        if x is None: continue
        dF = r["F"] - p["F"]
        dec, Fp, dok = r["mv"] <= TH_DEC, p["F"] <= TH_FPREV, dF >= TH_DF
        up = (r["bid"] + r["ask"]) > (p["bid"] + p["ask"])
        maxdF = dF if maxdF is None else max(maxdF, dF)
        U["evaluable"] += 1; U["dec"] += dec; U["Fprev"] += Fp; U["dF"] += dok; U["up"] += up
        trade = (e["t"], x["bid"] / e["ask"] - 1)
        arms["C"].append(trade)
        if dec and up: arms["B"].append(trade)
        if dec and Fp and dok and up: arms["A"].append(trade)
    res = {"universe": U, "max_dF": str(maxdF) if maxdF is not None else None, "arms": {}}
    for a, tr in arms.items():
        R = [g for _, g in tr]; out = {}
        for name, f in FEES.items():
            vals = R if f is None else [(1 + g) * (1 - f) / (1 + f) - 1 for g in R]
            out[name] = stats(vals)
        last, nonov = None, 0
        for t, _ in tr:
            if last is None or t - last >= HOLD: nonov += 1; last = t
        out["nonoverlap_windows"] = nonov
        res["arms"][a] = out
    return res

def integrity(disp, der):
    rep = {}
    if der is not None:
        idx, last = [], None
        for k, d in enumerate(der):
            key = (d["received"][:19], tuple(d.get("status") or []))
            if key != last: idx.append(k)
            last = key
        rep["display_exact_reconstruction"] = len(idx) == len(disp) and all(disp[i] == der[k] for i, k in enumerate(idx))
    t = [ts(r["received"]) for r in disp]
    rep["display_monotone"] = all(b >= a for a, b in zip(t, t[1:]))
    rep["terminal_event"] = bool(disp) and any(s in TERMINAL for s in disp[-1].get("status") or [])
    faults = [s for r in disp for s in (r.get("status") or [])
              if not s.startswith("missing") and s not in TERMINAL]
    rep["fault_statuses"] = len(faults)
    rep["first_second"], rep["last_second"] = (disp[0]["received"][:19], disp[-1]["received"][:19]) if disp else (None, None)
    return rep

def flat(res):
    f = {k: v for k, v in res["universe"].items()}
    for a, out in res["arms"].items():
        f[f"{a}.n"] = out["gross"]["n"]; f[f"{a}.wins"] = out["gross"].get("wins", 0)
        for scen, st in out.items():
            if isinstance(st, dict):
                for k, v in st.items():
                    if k.endswith("_pct"): f[f"{a}.{scen}.{k}"] = v
    return f

def check_claims(res, claims):
    f = flat(res); out = {}
    for k, v in claims.items():
        if k not in f: out[k] = "UNKNOWN KEY"; continue
        mine = f[k]
        if isinstance(v, str) and "." in v:
            q = D(1).scaleb(-len(v.split(".")[1]))
            ok = D(mine).quantize(q, ROUND_HALF_EVEN) == D(v)
        else:
            ok = D(str(mine)) == D(str(v))
        out[k] = "MATCH" if ok else "MISMATCH"
    return out

def main(argv):
    if sys.version_info[:2] != (3, 12): sys.exit("Python 3.12 required")
    def opt(name):
        if name in argv:
            i = argv.index(name); v = argv[i + 1]; del argv[i:i + 2]; return v
    der_p, cl_p = opt("--derived"), opt("--claims")
    if len(argv) != 1: sys.exit(__doc__)
    disp = rows_of(argv[0]); der = rows_of(der_p) if der_p else None
    res = evaluate(disp)
    out = {"evaluator": "SCL-003R1-V", "output": "LOCAL ONLY - market-derived; data-use permission not established",
           "delta_F": DELTA_F, "files": {"display_sha256": sha256(argv[0])},
           "integrity": integrity(disp, der), **res}
    if der_p: out["files"]["derived_sha256"] = sha256(der_p)
    if cl_p:
        cc = check_claims(res, json.load(open(cl_p, encoding="utf-8-sig")))
        out["claims_check"] = cc
        out["claims_verdict"] = "ALL MATCH" if cc and all(v == "MATCH" for v in cc.values()) else "MISMATCH OR UNKNOWN"
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    main(sys.argv[1:])
