"""Reproduces every number quoted in the 001-E documents. Writes results.json beside this file."""
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np
from scipy.stats import binom, norm

import detect_model as dm

SEED = 20261231
REPORTED = {"original": (40.77, 41.00), "weak": (16.12, 16.23),
            "decaying": (14.11, 14.17), "collective": (11.32, 29.87)}


def pct(x):
    return round(100 * float(x), 2)


def best(curve, ns=dm.NS):
    i = int(np.argmax(curve))
    return {"N": int(ns[i]), "p": pct(curve[i])}


def main():
    out = {}
    rng = np.random.default_rng(SEED)
    envs = dm.environments(0.1)
    C = dm.curves(envs)

    # 1. reconstruction
    sel, chosen = dm.probe_select(C, 500, 2500, rng)
    out["reconstruction_rho0.1"] = {
        k: {"reported_selected": REPORTED[k][0], "reconstructed_selected": pct(sel[k]),
            "reported_oracle": REPORTED[k][1], "reconstructed_oracle": best(C[k])} for k in dm.NAMES}
    out["probe_choice_N"] = {int(n): int(c) for n, c in
                             zip(*np.unique(dm.NS[chosen], return_counts=True))}
    out["probe_cost_obs_slots_per_selection"] = len(envs) * 2500 * dm.T

    # Monte Carlo cross-check of the closed form at four points
    chk = []
    for N, name in [(5, "original"), (6, "weak"), (6, "decaying"), (256, "collective")]:
        e, s, n = envs[N - 1], dm.signals(N)[name], 400_000
        K = rng.binomial(N, 0.5, size=(n, dm.T))
        sd = np.sqrt(N * (1 + 0.1 * (N - 1)) + 16 / np.maximum(K, 1))
        y = s + sd * rng.standard_normal((n, dm.T))
        hit = ((y > e.c) & (K > 0)).any(axis=1).mean()
        fa = (((y - s) > e.c) & (K > 0)).any(axis=1).mean()
        chk.append({"N": N, "signal": name, "exact": pct(e.detect(s)), "monte_carlo": pct(hit),
                    "false_alarm_mc": pct(fa)})
    out["monte_carlo_check"] = chk

    # 2. every rho: optimum per signal, delay at optimum
    out["by_rho"] = {}
    for rho in (0.0, 0.1, 0.3, 0.6):
        E = dm.environments(rho)
        c = dm.curves(E)
        row = {}
        for k in dm.NAMES:
            b = best(c[k])
            b["expected_delay"] = round(E[b["N"] - 1].delay(dm.signals(b["N"])[k]), 3)
            b["at_probe_optimum"] = pct(c[k][int(np.argmax(c["original"]))])
            row[k] = b
        out["by_rho"][str(rho)] = row

    # 3. ablations (rho = 0.1, original probe): what produces the interior optimum
    def optimum(c_meas, q):
        E = dm.environments(0.1, c_meas=c_meas, q=q)
        p = np.array([e.detect(np.full(dm.T, 4.0)) for e in E])
        return {**best(p), "monotone_decreasing": bool(np.all(np.diff(p) < 0))}

    out["ablation"] = {"reference (c_meas=16, q=0.5)": optimum(16.0, 0.5),
                       "no measurement error (c_meas=0, q=0.5)": optimum(0.0, 0.5),
                       "always observed (c_meas=16, q=1)": optimum(16.0, 1.0),
                       "neither (c_meas=0, q=1)": optimum(0.0, 1.0)}

    # 4. sensitivity of the absolute numbers to the unstated detector
    def known_k(calibrated):
        rows = {}
        for k in dm.NAMES:
            v = []
            for N in dm.NS:
                n = np.arange(1, N + 1)
                pk = binom.pmf(n, N, 0.5)
                sd = np.sqrt(N * (1 + 0.1 * (N - 1)) + 16 / n)
                per = dm.per_obs_alpha() / (pk.sum() if calibrated else 1.0)
                s = dm.signals(int(N))[k]
                v.append(1 - np.prod(1 - norm.sf(norm.isf(min(per, 1.0)) - s[:, None] / sd) @ pk))
            rows[k] = best(np.array(v))
        return rows

    out["detector_sensitivity"] = {"sees_K_uncalibrated_for_K0": known_k(False),
                                   "sees_K_calibrated": known_k(True)}

    # 5. simple selectors and what following one probe costs
    mean_var = np.array([np.sum(e.pk * e.sd ** 2) / e.pk.sum() for e in envs])
    picks = {"probe optimum / analytic noise model": int(np.argmax(C["original"])),
             "minimum observed variance": int(np.argmin(mean_var)),
             "maximum availability": int(np.argmax([e.pk.sum() for e in envs])),
             "participation-dependent probe (N/4)": int(np.argmax(C["collective"]))}
    sel_rows = {name: {"N": i + 1, **{k: pct(C[k][i]) for k in dm.NAMES}}
                for name, i in picks.items()}
    sel_rows["uniform random"] = {"N": None, **{k: pct(C[k].mean()) for k in dm.NAMES}}
    out["selectors_rho0.1"] = sel_rows

    # 6. weak-signal limit: ranking set by the noise slope alone
    slope = np.array([e.slope() for e in envs])
    tiny = np.array([e.detect(np.full(dm.T, 1e-3)) for e in envs])
    out["weak_signal_limit"] = {"argmax_slope_N": int(np.argmax(slope)) + 1,
                                "argmax_detection_amplitude_0.001_N": int(np.argmax(tiny)) + 1}

    # 7. identifiability and robust selection (rho = 0.1)
    q, v = dm.unrestricted_minimax(envs)
    out["unrestricted"] = {"minimax_regret_points": pct(v), "q_min": float(q.min()),
                           "q_max": float(q.max()), "uniform": 1 / len(envs),
                           "q_sum": float(q.sum())}
    env_rows = []
    nominal = int(np.argmax(C["original"]))
    for lo, hi in [(4, 4), (3.8, 4.2), (3.6, 4.4), (3, 5), (2, 8), (1, 16)]:
        perf = dm.envelope_scenarios(envs, lo, hi)
        _, value = dm.minimax_regret(perf)
        regret = perf.max(axis=1)[:, None] - perf
        env_rows.append({"amplitude_range": [lo, hi], "minimax_regret_points": pct(value),
                         "nominal_probe_choice_worst_regret": pct(regret[:, nominal].max()),
                         "uniform_worst_regret": pct(regret.mean(axis=1).max())})
    out["bounded_envelope"] = env_rows

    pw = []
    for bmax in (0.0, 0.25, 0.5, 0.75, 1.0):
        betas = np.linspace(0, bmax, 11)
        perf = np.array([[e.detect(np.full(dm.T, 4.0 * (e.N / 5.0) ** b)) for e in envs]
                         for b in betas])
        qq, value = dm.minimax_regret(perf)
        regret = perf.max(axis=1)[:, None] - perf
        pw.append({"beta_max": bmax, "minimax_regret_points": pct(value),
                   "nominal_probe_choice_worst_regret": pct(regret[:, nominal].max()),
                   "support_N": [int(n) for n in dm.NS[qq > 1e-6]]})
    out["power_law_class"] = pw

    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
    return out


if __name__ == "__main__":
    print(json.dumps(main(), indent=1))
