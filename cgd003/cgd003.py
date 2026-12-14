"""CGD-003: capital compartmentalization and profit extraction (synthetic).
Implements FREEZE.md exactly. Requires numpy. Writes cgd003_results.csv.
Run: python cgd003.py [outdir]
"""
import itertools, sys, csv, numpy as np

B, N, PATHS, EXH = 1.5, 250, 40_000, 10.0
POLICIES = "ABCDEF"


def scenarios():
    for i, (p, c, rho, unc, f) in enumerate(itertools.product(
            (0.35, 0.40, 0.45, 0.50), (0.0, 0.1), (0.0, 0.2), (False, True), (0.02, 0.05))):
        yield i, p, c, rho, unc, f


def run(i, p, c, rho, unc, f):
    rng = np.random.default_rng(20261213 + i)
    pt = rng.beta(100 * p, 100 * (1 - p), PATHS) if unc else np.full(PATHS, p)
    U = rng.random((N, PATHS))
    out = {}
    for pol in POLICIES:
        E = np.full(PATHS, 100.0); X = np.zeros(PATHS); peak = E.copy()
        halted = np.zeros(PATHS, bool); last = np.full(PATHS, -1)  # -1 none, 1 win, 0 loss
        Tpk = E.copy(); mdd = np.zeros(PATHS); touch = np.zeros(PATHS, bool)
        risk = np.zeros(PATHS); firstw = np.full(PATHS, np.nan); cdone = np.zeros(PATHS, bool)
        for t in range(N):
            halted |= E < EXH
            act = ~halted
            if pol in "ABC": D = f * E
            elif pol == "D": D = np.where(E < 0.9 * peak, 0.5, 1.0) * f * E
            elif pol == "E": D = f * 100 + 2 * f * np.maximum(E - 100, 0)
            else: D = np.full(PATHS, f * 100)
            D = np.minimum(D, E / (1 + c)) * act
            pw = np.where(last == -1, pt, np.where(last == 1, pt * (1 - rho) + rho, pt * (1 - rho)))
            win = U[t] < pw
            E = E + np.where(win, (B - c) * D, -(1 + c) * D)
            risk += D
            last = np.where(act, win.astype(int), last)
            if pol == "B":
                w = act & (E >= 125)
                firstw = np.where(w & np.isnan(firstw), t + 1, firstw)
                X = X + np.where(w, E - 100, 0); E = np.where(w, 100.0, E)
            if pol == "C":
                w = act & ~cdone & (E >= 200)
                firstw = np.where(w, t + 1, firstw)
                X = X + np.where(w, 100, 0); E = np.where(w, E - 100, E); cdone |= w
            peak = np.maximum(peak, E)
            T = E + X; Tpk = np.maximum(Tpk, T)
            mdd = np.maximum(mdd, 1 - T / Tpk); touch |= T <= 75
        T = E + X
        out[pol] = dict(T=T, X=X, halted=halted, touch=touch, mdd=mdd, risk=risk, firstw=firstw)
    rows = []
    TA = out["A"]["T"]
    for pol in POLICIES:
        o = out[pol]; d = o["T"] - TA
        rows.append(dict(
            scen=i, p=p, c=c, rho=rho, uncertainty=int(unc), f=f, policy=pol,
            mean_T=o["T"].mean(), se_mean_T=o["T"].std(ddof=1) / PATHS ** .5,
            median_T=np.median(o["T"]),
            paired_diff_vs_A=d.mean(), se_paired_diff=d.std(ddof=1) / PATHS ** .5,
            p_beats_A=(d > 1e-9).mean(), p_ties_A=(abs(d) <= 1e-9).mean(),
            p_recover=(o["T"] >= 100).mean(), p_impaired=(o["T"] < 75).mean(),
            p_exhausted=o["halted"].mean(), p_floor_touch=o["touch"].mean(),
            mdd_median=np.median(o["mdd"]), mdd_p95=np.quantile(o["mdd"], .95),
            mean_dollar_risk=o["risk"].mean(),
            profit_per_dollar_risked=(o["T"].mean() - 100) / o["risk"].mean(),
            mean_withdrawn=o["X"].mean(),
            mean_first_withdrawal_trade=np.nanmean(o["firstw"]) if np.isfinite(o["firstw"]).any() else np.nan,
            p_any_withdrawal=np.isfinite(o["firstw"]).mean()))
    return rows


if __name__ == "__main__":
    outdir = sys.argv[1] if len(sys.argv) > 1 else "."
    allrows = []
    for s in scenarios():
        allrows += run(*s)
    with open(f"{outdir}/cgd003_results.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(allrows[0])); w.writeheader(); w.writerows(allrows)
    print("rows", len(allrows))
