"""AR-MINI-001 implementation of protocol AR-MINI-001-A-C1.

Protocol SHA-256 9f6b513ad31a09840bce10004176ba2092677169bab727d35707518ba857040e
(candidate commit fc996b45067ba9b94b89cf56a6e87ce8028c9857).

Synthetic only. Statistical coverage is APPROXIMATE: percentile bootstrap over
200 independent groups, Wilson score intervals for single-arm counts.

Run only via:  python -I armini.py <new_output_dir>   (single use; refuses an
existing directory). Tests never use the experimental label prefix "ARMINI".
"""
import hashlib
import json
import math
import os
import statistics
import sys
import time

import numpy as np

PROTOCOL_SHA256 = "9f6b513ad31a09840bce10004176ba2092677169bab727d35707518ba857040e"
NUMPY_PIN = "2.5.3"
PREFIX = "ARMINI"
FAMILIES = ("F1", "F2", "F3", "F4", "F5", "N1", "N2")
N_GROUPS, N_CFG, N_EP, KEEP, W = 200, 100, 50, 20, 5
T_PRIMARY, T_DESCRIPTIVE = 10, 20
SIGMA = {"F1": 0.002, "F2": 0.002, "F3": 0.002, "F4": 0.002, "F5": 0.020, "N1": 0.002, "N2": 0.002}
N2_PREFIX_SD = 0.01
TEST_SD = 0.005
BOOT_SEED, BOOT_REPS = 20261218, 10000
TOL_GAIN_PP, TOL_FE = 0.10, 0.02
FE_NULL = 1.0 - KEEP / N_CFG  # 0.80


# ---------------- seeds and streams ----------------
def seed_int(k, g, prefix=PREFIX):
    return int.from_bytes(hashlib.sha256(f"{prefix}|{k}|{g}".encode("utf-8")).digest()[:8], "big")


def streams(seed):
    return [np.random.Generator(np.random.PCG64(c)) for c in np.random.SeedSequence(seed).spawn(4)]


def logu(rng, lo, hi, n):
    return np.exp(rng.uniform(math.log(lo), math.log(hi), n))


def draw_latent(rng):
    """Fixed order, always all draws (stream alignment, protocol §3)."""
    L = {}
    L["a"] = rng.uniform(0.70, 0.90, N_CFG)
    L["tau"] = np.exp(rng.uniform(math.log(2), math.log(20), N_CFG))
    L["f2_flag"] = rng.random(N_CFG) < 0.5
    L["f2_p"] = rng.integers(4, 12, N_CFG, endpoint=True)
    L["f2_L"] = rng.integers(5, 15, N_CFG, endpoint=True)
    L["f3_flag"] = rng.random(N_CFG) < 0.3
    L["f3_r"] = rng.integers(15, 35, N_CFG, endpoint=True)
    L["f3_d"] = rng.uniform(0.02, 0.10, N_CFG)
    L["f4_flag"] = rng.random(N_CFG) < 0.3
    L["f4_tau"] = np.exp(rng.uniform(math.log(20), math.log(60), N_CFG))
    L["f4_da"] = rng.uniform(0.02, 0.08, N_CFG)
    return L


def base(a, tau, e):
    """a, tau: (n,) ; e: (n, E) or scalar epochs -> clean base curve."""
    a = np.asarray(a, float)[..., None] if np.ndim(e) else np.asarray(a, float)
    tau = np.asarray(tau, float)[..., None] if np.ndim(e) else np.asarray(tau, float)
    return a - (a - 0.10) * np.exp(-np.asarray(e, float) / tau)


EPOCHS = np.arange(1, N_EP + 1)


def latent_curve(family, L, common):
    a, tau = L["a"].copy(), L["tau"].copy()
    E = np.broadcast_to(EPOCHS, (N_CFG, N_EP))
    if family == "F4":
        f = L["f4_flag"]
        tau[f] = L["f4_tau"][f]
        a[f] = a[f] + L["f4_da"][f]
    m = base(a, tau, E)
    if family == "F2":
        f, p, Ln = L["f2_flag"], L["f2_p"][:, None], L["f2_L"][:, None]
        plateau = base(a, tau, p.astype(float))           # base_i(p)
        shifted = base(a, tau, np.maximum(E - Ln, 1))     # base_i(e - L) (only used where e >= p+L >= 9)
        mm = np.where(E < p, m, np.where(E < p + Ln, plateau, shifted))
        m = np.where(f[:, None], mm, m)
    elif family == "F3":
        f, r, d = L["f3_flag"], L["f3_r"][:, None], L["f3_d"][:, None]
        dec = np.where(E < r, 0.0, np.where(E < r + 10, d * (E - r + 1) / 10.0, d))
        m = np.where(f[:, None], m - dec, m)
    elif family in ("N1", "N2"):
        ac, tc = common
        c = ac - (ac - 0.10) * np.exp(-EPOCHS / tc)
        after = c[9] + m - m[:, 9:10]                      # c(10) + base_i(e) - base_i(10)
        m = np.where(E <= T_PRIMARY, np.broadcast_to(c, (N_CFG, N_EP)), after)
    return m


def generate(family, g, prefix=PREFIX):
    """Returns (v, test, m, latent). v: (100, 50) validation; test: (100,)."""
    r_lat, r_com, r_eps, r_eta = streams(seed_int(family, g, prefix))
    L = draw_latent(r_lat)
    common = (r_com.uniform(0.70, 0.90), float(np.exp(r_com.uniform(math.log(2), math.log(20)))))
    z = r_eps.normal(0.0, 1.0, (N_CFG, N_EP))
    eta = r_eta.normal(0.0, TEST_SD, N_CFG)
    m = latent_curve(family, L, common)
    noise = SIGMA[family] * z
    if family == "N1":
        noise[:, :T_PRIMARY] = 0.0
    elif family == "N2":
        noise[:, :T_PRIMARY] = N2_PREFIX_SD * z[:, :T_PRIMARY]
    v = np.clip(m + noise, 0.0, 1.0)
    return v, m[:, -1] + eta, m, L


# ---------------- ranking (sees only a prefix copy) ----------------
def doubled_midranks(x):
    """Rank 1 = highest value; ties get doubled average rank (an integer)."""
    x = np.asarray(x, float)
    order = np.argsort(-x, kind="stable")
    xs = x[order]
    out = np.empty(len(x), dtype=np.int64)
    i = 0
    while i < len(xs):
        j = i
        while j + 1 < len(xs) and xs[j + 1] == xs[i]:
            j += 1
        out[order[i:j + 1]] = (i + 1) + (j + 1)
        i = j + 1
    return out


def _top_ids(key):
    """Select KEEP ids with smallest key; ties -> lowest id."""
    ids = np.arange(len(key))
    return sorted(np.lexsort((ids, key))[:KEEP].tolist())


def rank_B(prefix):
    return _top_ids(-prefix[:, -1])


def c_score(prefix):
    t = prefix.shape[1]
    V = prefix[:, -1]
    dv = np.diff(prefix[:, t - W - 1:t], axis=1)           # Δv for epochs t-4..t
    S = -np.std(dv, axis=1, ddof=0)
    P = (dv > 0).sum(axis=1).astype(float)
    D = (doubled_midranks(prefix[:, t - W - 1]) - doubled_midranks(V)).astype(float)
    return 3 * doubled_midranks(V) + doubled_midranks(S) + doubled_midranks(P) + doubled_midranks(D)


def rank_C(prefix):
    return _top_ids(c_score(prefix))


def ranker(prefix_copy):
    """Concealment boundary: receives only a (100, t) copy of validation values."""
    if not isinstance(prefix_copy, np.ndarray) or prefix_copy.shape[0] != N_CFG or prefix_copy.shape[1] >= N_EP:
        raise ValueError("ranker accepts only a strict prefix")
    return {"B": rank_B(prefix_copy), "C": rank_C(prefix_copy)}


def retention_hash(ret):
    return hashlib.sha256(json.dumps(ret, sort_keys=True).encode()).hexdigest()


def final_choice(v50, ids):
    ids = sorted(ids)
    return min(ids, key=lambda i: (-v50[i], i))


# ---------------- per group evaluation ----------------
def evaluate_group(v, test, t):
    prefix = v[:, :t].copy()
    prefix.setflags(write=False)
    ret = ranker(prefix)
    h = retention_hash(ret)                                   # sealed before future access
    v50 = v[:, -1]
    a_ch = final_choice(v50, range(N_CFG))
    b_ch, c_ch = final_choice(v50, ret["B"]), final_choice(v50, ret["C"])
    return {"hash": h, "same_sets": ret["B"] == ret["C"], "retB": ret["B"], "retC": ret["C"],
            "G": 100.0 * (test[c_ch] - test[b_ch]),
            "RB": 100.0 * (test[a_ch] - test[b_ch]), "RC": 100.0 * (test[a_ch] - test[c_ch]),
            "b": int(a_ch not in ret["B"]), "c": int(a_ch not in ret["C"])}


# ---------------- statistics (approximate coverage) ----------------
def boot_indices(family_index, n=N_GROUPS, reps=BOOT_REPS, seed=BOOT_SEED):
    child = np.random.SeedSequence(seed).spawn(len(FAMILIES))[family_index]
    return np.random.Generator(np.random.PCG64(child)).integers(0, n, (reps, n))


def paired_boot_ci(G, Delta, idx, lo=0.025, hi=0.975):
    G, Delta = np.asarray(G, float), np.asarray(Delta, float)
    mg, md = G[idx].mean(axis=1), Delta[idx].mean(axis=1)
    return ([float(np.quantile(mg, lo)), float(np.quantile(mg, hi))],
            [float(np.quantile(md, lo)), float(np.quantile(md, hi))])


def wilson(k, n, alpha):
    z = statistics.NormalDist().inv_cdf(1 - alpha / 2)
    p = k / n
    den = 1 + z * z / n
    cen = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [cen - half, cen + half]


def verdict(g_ci, d_ci, g_mean):
    if g_ci[1] < 0 or d_ci[0] > TOL_FE:
        return "DEGRADES"
    if g_ci[0] > 0 and d_ci[1] <= TOL_FE:
        return "IMPROVES (below practical tolerance)" if g_mean < TOL_GAIN_PP else "IMPROVES"
    if -TOL_GAIN_PP <= g_ci[0] and g_ci[1] <= TOL_GAIN_PP and -TOL_FE <= d_ci[0] and d_ci[1] <= TOL_FE:
        return "PRACTICALLY EQUIVALENT"
    return "UNRESOLVED"


def check_n1(rows):
    ok = all(r["same_sets"] and r["G"] == 0.0 for r in rows)
    return "PASS" if ok else "INVALID_PIPELINE"


def check_n2(rows, idx):
    a = 0.05 / 3
    G = [r["G"] for r in rows]
    D = [r["c"] - r["b"] for r in rows]
    g_ci, _ = paired_boot_ci(G, D, idx, a / 2, 1 - a / 2)
    nb, nc, n = sum(r["b"] for r in rows), sum(r["c"] for r in rows), len(rows)
    wb, wc = wilson(nb, n, a), wilson(nc, n, a)
    ok = g_ci[0] <= 0 <= g_ci[1] and wb[0] <= FE_NULL <= wb[1] and wc[0] <= FE_NULL <= wc[1]
    return ("PASS" if ok else "NEGATIVE_CONTROL_REJECTED"), {"G_ci_9833": g_ci, "FE_B_wilson_9833": wb,
                                                               "FE_C_wilson_9833": wc, "FE_B": nb, "FE_C": nc}


def summarize_family(fi, rows, with_verdict):
    G = [r["G"] for r in rows]
    D = [r["c"] - r["b"] for r in rows]
    idx = boot_indices(fi, n=len(rows))
    g_ci, d_ci = paired_boot_ci(G, D, idx)
    n = len(rows)
    s = {"G_mean_pp": float(np.mean(G)), "G_ci95": g_ci, "FEdiff_mean": float(np.mean(D)), "FEdiff_ci95": d_ci,
         "RB_mean_pp": float(np.mean([r["RB"] for r in rows])), "RC_mean_pp": float(np.mean([r["RC"] for r in rows])),
         "FE_B": sum(r["b"] for r in rows) / n, "FE_C": sum(r["c"] for r in rows) / n,
         "retention_hashes_sha256": hashlib.sha256("".join(r["hash"] for r in rows).encode()).hexdigest()}
    if with_verdict:
        s["verdict"] = verdict(g_ci, d_ci, s["G_mean_pp"])
    return s, idx


def run(prefix=PREFIX, n_groups=N_GROUPS):
    t_wall0, t_cpu0 = time.perf_counter(), time.process_time()
    cscore_cpu = 0.0
    out = {"protocol_sha256": PROTOCOL_SHA256, "numpy": np.__version__, "python": "%d.%d.%d" % sys.version_info[:3],
           "coverage_note": "approximate: percentile bootstrap over independent groups; Wilson score intervals",
           "epochs_B_C": 100 * T_PRIMARY + KEEP * (N_EP - T_PRIMARY), "epochs_A": N_CFG * N_EP, "families": {}}
    rows_by = {}
    for fi, fam in enumerate(FAMILIES):
        r10, r20 = [], []
        for g in range(1, n_groups + 1):
            v, test, _, _ = generate(fam, g, prefix)
            c0 = time.process_time(); c_score(v[:, :T_PRIMARY].copy()); cscore_cpu += time.process_time() - c0
            r10.append(evaluate_group(v, test, T_PRIMARY))
            r20.append(evaluate_group(v, test, T_DESCRIPTIVE))
        rows_by[fam] = r10
        prim, idx = summarize_family(fi, r10, with_verdict=fam.startswith("F"))
        desc, _ = summarize_family(fi, r20, with_verdict=False)
        out["families"][fam] = {"t10": prim, "t20_descriptive": desc}
        if fam == "N2":
            out["N2_check"], out["N2_detail"] = check_n2(r10, idx)
    out["N1_check"] = check_n1(rows_by["N1"])
    if out["N1_check"] != "PASS":
        for fam in FAMILIES[:5]:
            out["families"][fam]["t10"].pop("verdict", None)
        out["status"] = "INVALID_PIPELINE: no F verdicts issued"
    elif out["N2_check"] != "PASS":
        out["status"] = "NEGATIVE_CONTROL_REJECTED: F verdicts descriptive only (flagged)"
    else:
        out["status"] = "CONTROLS_PASS: F verdicts exploratory, unadjusted across families"
    out["elapsed_s_perf_counter"] = round(time.perf_counter() - t_wall0, 3)
    out["cpu_s_process_time_total"] = round(time.process_time() - t_cpu0, 3)
    out["cpu_s_process_time_cscore_t10"] = round(cscore_cpu, 4)
    return out


def main(argv):
    if len(argv) != 2:
        print("usage: armini.py <new_output_dir>")
        return 2
    if np.__version__ != NUMPY_PIN:
        print(f"REFUSED: numpy {np.__version__} != pinned {NUMPY_PIN}")
        return 2
    out = argv[1]
    if os.path.exists(out):
        print("REFUSED: output directory exists (single use)")
        return 2
    os.makedirs(out)
    res = run()
    p = os.path.join(out, "AR_MINI_001_RESULT.json")
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=2, sort_keys=True)
        f.write("\n")
    with open(p, "rb") as f:
        h = hashlib.sha256(f.read()).hexdigest()
    with open(p + ".sha256", "w", encoding="ascii", newline="\n") as f:
        f.write(f"{h}  AR_MINI_001_RESULT.json\n")
    print(res["status"]); print("SHA256", h)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
