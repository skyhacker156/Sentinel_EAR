"""AR-MINI-002 implementation of protocol AR-MINI-002-B-C2 (B-C1 plus section 9, terminal records).

Protocol SHA-256 a0233d15105a8ea57ef91636dde4d9741f4955bdb5b3b268e982b6bc358315d3
(commit 4a659ab38162be42bb5ba45cb1b3a93f50605ff7). Synthetic only.
Statistical coverage is APPROXIMATE (percentile bootstrap); N2 FE tests are exact binomial.

Separate execution paths (single use each, durable per-user markers):
  python -I ar2.py cal <new_out_dir>
  python -I ar2.py e1  <cal_seal.json> <externally_committed_seal_sha256> <new_out_dir>
Exit codes: 0 completed (including INVALID_PIPELINE), 2 refused, 3 execution failure after the marker was reserved.
Tests use only prefixes starting with "AR2FIX" and fixture bootstrap seeds.
"""
import hashlib
import json
import math
import os
import re
import sys
import time

import numpy as np

PROTOCOL_SHA256 = "a0233d15105a8ea57ef91636dde4d9741f4955bdb5b3b268e982b6bc358315d3"
MARKER_PROTOCOL_ID = "5397c223b87e8bbe"     # B-C1: an amendment opens no new single-use allowance (section 9)
NUMPY_PIN, PYTHON_PIN = "2.5.3", (3, 13)
N_CFG, N_EP, KEEP, W = 100, 50, 20, 5
CHECKPOINTS = (6, 10, 12, 15, 18, 20, 30)
PRIMARY = (10, 20)
GRID = (1, 2, 3, 4, 6, 9, 15, math.inf)
F_FAMS = ("F1", "F2", "F3", "F4", "F5")
SIGMA = {"F1": 0.002, "F2": 0.002, "F3": 0.002, "F4": 0.002, "F5": 0.020}
TEST_SD, CTRL_T, CTRL_PREFIX_SD, CTRL_SD = 0.005, 30, 0.01, 0.002
PFX = {"DEV": "AR2DEV", "CONF": "AR2CONF", "HOLD": "AR2HOLD", "CTRL": "AR2CTRL"}
FIX_PREFIX = "AR2FIX"
# Protocol section 2: exact seed labels {P}|{family}|{g}; disjoint prefixes and their families
PREFIX_FAMILIES = {"AR2DEV": F_FAMS, "AR2CONF": F_FAMS, "AR2HOLD": ("H1",), "AR2CTRL": ("N1-30", "N2-30"),
                   FIX_PREFIX: F_FAMS + ("H1", "N1-30", "N2-30")}
ARMS = ("B", "C", "D")
TIE_SHARE = 0.05
N_DEV, N_CONF, N_HOLD, N_CTRL = 100, 200, 200, 200
PREFIX_MAX_G = {"AR2DEV": N_DEV, "AR2CONF": N_CONF, "AR2HOLD": N_HOLD, "AR2CTRL": N_CTRL, FIX_PREFIX: 200}
RESULT_FILES = ("AR2_CAL_SEAL.json", "AR2_CONFIRMATION.json", "AR2_H1_TRANSFER.json")
TERMINAL_FILE = "AR2_TERMINAL_ERROR.json"
BOOT_CONF, BOOT_N2, BOOT_H1, REPS = 20261219, 20261221, 20261222, 10000
FE_TOL_DEN = 50                      # section 5 inclusive FE tolerance 0.02 = 1/50, compared exactly
MARGIN_PP, N2_ALPHA_BINOM = 0.10, 0.00625
DEV_MANIFEST_SCHEMA = "AR2-DEV-MANIFEST-1"
N2_Q = (0.003125, 0.996875)
MARKER_DIR = os.path.join(os.path.expanduser("~"), ".sentinel_markers")
CAL_MARKER = os.path.join(MARKER_DIR, "AR-MINI-002_%s_CAL.marker" % MARKER_PROTOCOL_ID)
E1_MARKER = os.path.join(MARKER_DIR, "AR-MINI-002_%s_E1.marker" % MARKER_PROTOCOL_ID)
EPOCHS = np.arange(1, N_EP + 1)
IDS20 = list(range(KEEP))


# ---------------- seeds / generators (F1-F5 identical to AR-MINI-001-A-C1) ----------------
def check_label(k, g, prefix):
    """Refuse any seed label outside protocol section 2 (before any seed is derived)."""
    if prefix not in PREFIX_FAMILIES or k not in PREFIX_FAMILIES[prefix]:
        raise ValueError("seed label not in protocol: %r|%r" % (prefix, k))
    if not (isinstance(g, int) and not isinstance(g, bool) and 1 <= g <= PREFIX_MAX_G[prefix]):
        raise ValueError("group number out of protocol range: %r" % (g,))


def seed_int(k, g, prefix):
    return int.from_bytes(hashlib.sha256(f"{prefix}|{k}|{g}".encode("utf-8")).digest()[:8], "big")


def streams(seed):
    return [np.random.Generator(np.random.PCG64(c)) for c in np.random.SeedSequence(seed).spawn(5)]


def draw_latent(rng):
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
    a = np.asarray(a, float)[..., None] if np.ndim(e) else np.asarray(a, float)
    tau = np.asarray(tau, float)[..., None] if np.ndim(e) else np.asarray(tau, float)
    return a - (a - 0.10) * np.exp(-np.asarray(e, float) / tau)


def f_latent(family, L):
    a, tau = L["a"].copy(), L["tau"].copy()
    E = np.broadcast_to(EPOCHS, (N_CFG, N_EP))
    if family == "F4":
        f = L["f4_flag"]; tau[f] = L["f4_tau"][f]; a[f] = a[f] + L["f4_da"][f]
    m = base(a, tau, E)
    if family == "F2":
        f, p, Ln = L["f2_flag"], L["f2_p"][:, None], L["f2_L"][:, None]
        mm = np.where(E < p, m, np.where(E < p + Ln, base(a, tau, p.astype(float)), base(a, tau, np.maximum(E - Ln, 1))))
        m = np.where(f[:, None], mm, m)
    elif family == "F3":
        f, r, d = L["f3_flag"], L["f3_r"][:, None], L["f3_d"][:, None]
        dec = np.where(E < r, 0.0, np.where(E < r + 10, d * (E - r + 1) / 10.0, d))
        m = np.where(f[:, None], m - dec, m)
    return m


def generate(family, g, prefix):
    """Returns (v, test, m, tie_order). tie_order is a permutation only for N2-30, else None."""
    check_label(family, g, prefix)
    r_lat, r_com, r_eps, r_eta, r_tie = streams(seed_int(family, g, prefix))
    E = np.broadcast_to(EPOCHS, (N_CFG, N_EP))
    if family == "H1":
        a = r_lat.uniform(0.70, 0.90, N_CFG)
        tau = np.exp(r_lat.uniform(math.log(1), math.log(10), N_CFG))
        beta = r_lat.uniform(0.5, 1.5, N_CFG)
        s = r_lat.uniform(0.0, 0.04, N_CFG)
        m = a[:, None] - (a[:, None] - 0.10) * (1 + E / tau[:, None]) ** (-beta[:, None])
        m = m + np.where(E >= 25, s[:, None] * (1 - np.exp(-(E - 24) / 3.0)), 0.0)
        z = r_eps.normal(0.0, 1.0, (N_CFG, N_EP))
        sig = 0.002 + 0.01 * np.exp(-EPOCHS / 8.0)
        v = np.clip(m + sig[None, :] * z, 0.0, 1.0)
        eta = r_eta.normal(0.0, TEST_SD, N_CFG)
        return v, m[:, -1] + eta, m, None
    L = draw_latent(r_lat)
    ac = r_com.uniform(0.70, 0.90); tc = float(np.exp(r_com.uniform(math.log(2), math.log(20))))
    z = r_eps.normal(0.0, 1.0, (N_CFG, N_EP))
    eta = r_eta.normal(0.0, TEST_SD, N_CFG)
    if family in F_FAMS:
        m = f_latent(family, L)
        v = np.clip(m + SIGMA[family] * z, 0.0, 1.0)
        return v, m[:, -1] + eta, m, None
    if family in ("N1-30", "N2-30"):
        base_m = base(L["a"], L["tau"], E)
        c = ac - (ac - 0.10) * np.exp(-EPOCHS / tc)
        after = c[CTRL_T - 1] + base_m - base_m[:, CTRL_T - 1:CTRL_T]
        m = np.where(E <= CTRL_T, np.broadcast_to(c, (N_CFG, N_EP)), after)
        noise = CTRL_SD * z
        if family == "N1-30":
            noise[:, :CTRL_T] = 0.0
            tie = None
        else:
            noise[:, :CTRL_T] = CTRL_PREFIX_SD * z[:, :CTRL_T]
            tie = r_tie.permutation(N_CFG)
        v = np.clip(m + noise, 0.0, 1.0)
        return v, m[:, -1] + eta, m, tie
    raise ValueError("unknown family")


# ---------------- ranking (prefix copies only) ----------------
# ---------------- computational accounting (protocol section 8) ----------------
TIMING = {}


def timing_reset():
    TIMING.clear()


def _acc(key, p0, c0):
    d = TIMING.setdefault(key, [0.0, 0.0, 0])
    d[0] += time.perf_counter() - p0
    d[1] += time.process_time() - c0
    d[2] += 1


def timing_report():
    rep = {k: {"perf_counter_s": round(v[0], 6), "process_time_s": round(v[1], 6), "calls": v[2]}
           for k, v in sorted(TIMING.items())}
    score_p = sum(v[0] for k, v in TIMING.items() if k.startswith("score_"))
    score_c = sum(v[1] for k, v in TIMING.items() if k.startswith("score_"))
    if "evaluate_total" in TIMING:
        rep["evaluation_bookkeeping_excl_scoring"] = {
            "perf_counter_s": round(TIMING["evaluate_total"][0] - score_p, 6),
            "process_time_s": round(TIMING["evaluate_total"][1] - score_c, 6)}
    return rep


def timed_generate(family, g, prefix, gen=None):
    p0, c0 = time.perf_counter(), time.process_time()
    out = (gen or generate)(family, g, prefix)
    _acc("generate_" + family, p0, c0)
    return out


# ---------------- ranking (prefix copies only) ----------------
def doubled_midranks(x):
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


def features(prefix):
    t = prefix.shape[1]
    V = prefix[:, -1]
    dv = np.diff(prefix[:, t - W - 1:t], axis=1)
    S = -np.std(dv, axis=1, ddof=0)
    P = (dv > 0).sum(axis=1).astype(float)
    D = (doubled_midranks(prefix[:, t - W - 1]) - doubled_midranks(V)).astype(float)
    return V, S, P, D


def scores(prefix, w):
    """Integer score for finite w (lower is better); None for w = inf (B)."""
    if math.isinf(w):
        return None
    V, S, P, D = features(prefix)
    return int(w) * doubled_midranks(V) + doubled_midranks(S) + doubled_midranks(P) + doubled_midranks(D)


def top_ids(key):
    ids = np.arange(len(key))
    return sorted(np.lexsort((ids, key))[:KEEP].tolist())


def retain(prefix, w):
    sc = scores(prefix, w)
    return top_ids(-prefix[:, -1]) if sc is None else top_ids(sc)


def boundary_tie(key):
    o = np.sort(np.asarray(key, float))
    return bool(o[KEEP - 1] == o[KEEP])


def _rank(prefix_copy, weights):
    """Concealment boundary. Returns (retention by arm, ranking key by arm; lower key is better)."""
    if not isinstance(prefix_copy, np.ndarray) or prefix_copy.shape[0] != N_CFG or prefix_copy.shape[1] >= N_EP:
        raise ValueError("ranker accepts only a strict prefix")
    t = prefix_copy.shape[1]
    keys = {}
    p0, c0 = time.perf_counter(), time.process_time()
    keys["B"] = -prefix_copy[:, -1]
    _acc("score_B_t%d" % t, p0, c0)
    for arm, w in weights.items():
        p0, c0 = time.perf_counter(), time.process_time()
        sc = scores(prefix_copy, w)
        keys[arm] = -prefix_copy[:, -1] if sc is None else sc
        _acc("score_%s_t%d" % (arm, t), p0, c0)
    return {arm: top_ids(k) for arm, k in keys.items()}, keys


def ranker(prefix_copy, weights):
    return _rank(prefix_copy, weights)[0]


def final_choice(v50, ids, tie_order=None):
    pos = np.arange(N_CFG) if tie_order is None else np.argsort(tie_order)  # position in permutation
    return min(sorted(ids), key=lambda i: (-v50[i], pos[i]))


def top_tie(vals):
    s = np.sort(np.asarray(vals, float))[::-1]
    return bool(len(s) > 1 and s[0] == s[1])


def clipped(a):
    """Values at a clip bound (0 or 1); for these generators such values arise only from clipping."""
    return int(((a <= 0.0) | (a >= 1.0)).sum())


def diagnostics(prefix, keys):
    V, S, P, D = features(prefix)
    d = {"distinct_V": int(len(np.unique(V))), "distinct_S": int(len(np.unique(S))),
         "distinct_P": int(len(np.unique(P))), "distinct_D": int(len(np.unique(D))),
         "clipped_in_prefix": clipped(prefix), "retention_tie": {}, "score_sd": {}, "distinct_scores": {}}
    for arm, k in keys.items():
        d["retention_tie"][arm] = boundary_tie(k)
        d["score_sd"][arm] = float(np.std(np.asarray(k, float)))
        d["distinct_scores"][arm] = int(len(np.unique(k)))
    return d


def evaluate_group(v, test, tie_order, arm_weights_by_t):
    """arm_weights_by_t: {t: {'C':3,'D':w_t,...}}. Seals all retention lists before reading finals/tests."""
    p_all, c_all = time.perf_counter(), time.process_time()
    rets, diags = {}, {}
    for t in CHECKPOINTS:
        pref = v[:, :t].copy(); pref.setflags(write=False)
        rets[t], keys = _rank(pref, arm_weights_by_t[t])
        diags[t] = diagnostics(pref, keys)
    seal = hashlib.sha256(json.dumps({str(t): rets[t] for t in rets}, sort_keys=True).encode()).hexdigest()
    v50 = v[:, -1]                                         # future values read only after the seal
    a_ch = final_choice(v50, range(N_CFG), tie_order)
    res = {"seal": seal, "final_tie": top_tie(v50), "t": {}}
    for t in CHECKPOINTS:
        diags[t]["clipped_after_cutoff"] = clipped(v[:, t:])
        row = {}
        for arm, ids in rets[t].items():
            ch = final_choice(v50, ids, tie_order)
            row[arm] = {"test": float(test[ch]), "fe": int(a_ch not in ids), "ids": ids,
                        "final_tie": top_tie(v50[ids])}
        res["t"][t] = row
    res["diag"] = diags
    _acc("evaluate_total", p_all, c_all)
    return res


# ---------------- statistics ----------------
def strat_indices(seed, reps=REPS, n_fam=5, n=200):
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence(seed).spawn(1)[0])).integers(0, n, (reps, n_fam, n))


def group_indices(seed, reps=REPS, n=200):
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence(seed).spawn(1)[0])).integers(0, n, (reps, n))


def strat_boot(X, idx):
    """X: (n_fam, n) per-group values; equal family weight; returns replicate means."""
    p0, c0 = time.perf_counter(), time.process_time()
    nf = X.shape[0]
    out = X[np.arange(nf)[None, :, None], idx].mean(axis=2).mean(axis=1)
    _acc("bootstrap", p0, c0)
    return out


def group_boot(x, idx):
    p0, c0 = time.perf_counter(), time.process_time()
    out = np.asarray(x, float)[idx].mean(axis=1)
    _acc("bootstrap", p0, c0)
    return out


def q(x, p):
    return float(np.quantile(x, p))


def binom_minlike_p(k, n, p):
    pmf = [math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(n + 1)]
    ref = pmf[k] * (1 + 1e-7)
    return float(min(1.0, sum(x for x in pmf if x <= ref)))


def test_result(boot, kind, structural=False):
    """kind 'upper': pass if q(.9875) < 0; 'lower': pass if q(.0125) > 0."""
    if structural:
        return "STRUCTURAL"
    if np.all(boot == boot[0]):
        return "UNRESOLVED"
    return "PASS" if (q(boot, 0.9875) < 0 if kind == "upper" else q(boot, 0.0125) > 0) else "FAIL"


def decide(T1, T2, T3, gate_pass):
    if T1 == "PASS" and T2 == "PASS" and gate_pass:
        return "CROSSOVER CONFIRMED" if T3 == "PASS" else "DECLINE CONFIRMED, REVERSAL UNRESOLVED"
    if T1 == "PASS" and T2 == "PASS" and not gate_pass:
        return "INCONCLUSIVE — FE gate blocked"
    return "INCONCLUSIVE"


def attribution(w20, T4, gd20_ci):
    if math.isinf(w20):
        return ["baseline selected on development (T4 not interpreted)"]
    if w20 == 3:
        return ["selected weight equals C (T4 structurally zero, not interpreted)"]
    out = []
    if T4 == "PASS":
        out.append("selected weight %g outperforms C at t=20" % w20)
    if gd20_ci[0] >= -MARGIN_PP:
        out.append("selected rule non-inferior to B within 0.10 pp")
    if gd20_ci[1] < 0:
        out.append("selected rule underperforms B")
    return out or ["no claim"]


def fe_boot_totals(D, idx):
    """Exact integer totals of paired FE differences per bootstrap replicate.

    D: integer (n_fam, n) with idx (reps, n_fam, n), or integer (n,) with idx (reps, n)."""
    p0, c0 = time.perf_counter(), time.process_time()
    D = np.asarray(D)
    if not np.issubdtype(D.dtype, np.integer):
        raise TypeError("paired FE differences must be integers")
    if D.ndim == 2:
        out = D[np.arange(D.shape[0])[None, :, None], idx].sum(axis=(1, 2))
    else:
        out = D[idx].sum(axis=1)
    _acc("bootstrap", p0, c0)
    return out


def fe_gate_totals(totals, observed_total, n_rows):
    """Inclusive section 5 gate in integer arithmetic: linear 0.95 quantile of totals / n_rows <= 1/50.

    The linear (NumPy default) quantile sits at order position 19(R-1)/20, so 20 x quantile is an integer.
    Equal group counts per family make total / n_rows the equal-family mean. Floats are for reporting only."""
    o = sorted(int(x) for x in totals)
    lo, rem = divmod(19 * (len(o) - 1), 20)
    up20 = o[lo] * (20 - rem) + (o[lo + 1] * rem if rem else 0)
    obs = int(observed_total)
    ok = FE_TOL_DEN * up20 <= 20 * n_rows
    breach = FE_TOL_DEN * obs > n_rows
    return {"pass": ok, "upper95": up20 / (20 * n_rows), "observed_diff": obs / n_rows,
            "failure_type": None if ok else ("observed_breach" if breach else "uncertain_bound"),
            "exact": {"observed_total": obs, "upper95_total_x20": up20, "paired_rows": n_rows}}


def fe_gate(D, idx):
    D = np.asarray(D)
    return fe_gate_totals(fe_boot_totals(D, idx), int(D.sum()), int(D.size))


# ---------------- run helpers ----------------
def weights_by_t(wt):
    return {t: {"C": 3, "D": wt[str(t)]} for t in CHECKPOINTS}


def collect(fam, prefix, n, arm_w, gen=None):
    rows = []
    for g in range(1, n + 1):
        v, test, _, tie = timed_generate(fam, g, prefix, gen)
        rows.append(evaluate_group(v, test, tie, arm_w))
    return rows


def gains(rows, arm, t):
    return np.array([100.0 * (r["t"][t][arm]["test"] - r["t"][t]["B"]["test"]) for r in rows])


def fediff(rows, arm, t):
    return np.array([r["t"][t][arm]["fe"] - r["t"][t]["B"]["fe"] for r in rows], dtype=np.int64)


def _m(x):
    return float(np.mean(x)) if len(x) else None


def summarize(rows, arms=ARMS):
    """Section 6 diagnostics for one family: per arm and checkpoint."""
    out = {"n_groups": len(rows), "A_final_tie_share": _m([r["final_tie"] for r in rows]), "t": {}}
    for t in CHECKPOINTS:
        dg = [r["diag"][t] for r in rows]
        d = {"clipped_in_prefix_total": int(sum(x["clipped_in_prefix"] for x in dg)),
             "clipped_after_cutoff_total": int(sum(x["clipped_after_cutoff"] for x in dg)),
             "distinct_mean": {k: _m([x["distinct_" + k] for x in dg]) for k in "VSPD"},
             "arms": {}}
        for a in arms:
            d["arms"][a] = {"retention_tie_share": _m([x["retention_tie"][a] for x in dg]),
                            "final_tie_share": _m([r["t"][t][a]["final_tie"] for r in rows]),
                            "score_sd_mean": _m([x["score_sd"][a] for x in dg]),
                            "distinct_scores_mean": _m([x["distinct_scores"][a] for x in dg]),
                            "fe_share": _m([r["t"][t][a]["fe"] for r in rows]),
                            "mean_gain_pp_vs_B": None if a == "B" else _m(gains(rows, a, t))}
        if t in PRIMARY:
            d["TIE_SENSITIVE"] = any(d["arms"][a]["retention_tie_share"] > TIE_SHARE for a in arms)
        out["t"][str(t)] = d
    return out


def pooled_tie_flags(fam_rows):
    flags = {}
    for t in PRIMARY:
        shares = {a: _m([r["diag"][t]["retention_tie"][a] for f in fam_rows for r in fam_rows[f]]) for a in ARMS}
        flags[str(t)] = {"retention_tie_share": shares, "TIE_SENSITIVE": any(s > TIE_SHARE for s in shares.values())}
    return flags


def _finite(x):
    return isinstance(x, float) and math.isfinite(x)


def n1_check(rows, required):
    """Exact: required row count, every checkpoint, exactly arms B,C,D, ids 0-19, zero gain."""
    det = {"rows": len(rows), "required": required, "bad": []}
    if required < 1 or len(rows) != required:
        return "INVALID_PIPELINE", det
    for gi, r in enumerate(rows, 1):
        tt = r.get("t") if isinstance(r, dict) else None
        if not isinstance(tt, dict) or set(tt) != set(CHECKPOINTS):
            det["bad"].append([gi, "checkpoints", sorted(str(x) for x in tt) if isinstance(tt, dict) else None]); continue
        for t in CHECKPOINTS:
            row = tt[t]
            if not isinstance(row, dict) or set(row) != set(ARMS):
                det["bad"].append([gi, t, "arms", sorted(str(x) for x in row) if isinstance(row, dict) else None]); continue
            cell = {a: (row[a] if isinstance(row[a], dict) else {}) for a in ARMS}
            for a in ARMS:
                ids, test = cell[a].get("ids"), cell[a].get("test")
                if not isinstance(ids, list) or ids != IDS20:
                    det["bad"].append([gi, t, a, "ids"])
                if not _finite(test) or not _finite(cell["B"].get("test")) or test != cell["B"]["test"]:
                    det["bad"].append([gi, t, a, "gain"])
    det["bad"] = det["bad"][:50]
    return ("PASS" if not det["bad"] else "INVALID_PIPELINE"), det


def n1_stage(ctrl_prefix, n_ctrl, aw, gen=None):
    """Section 6: N1-30 first. Always returns (status, detail, diagnostics or None), so a consumed run can
    publish its terminal INVALID_PIPELINE. Diagnostics are computed only after an exact pass."""
    step = "collect"
    try:
        rows = collect("N1-30", ctrl_prefix, n_ctrl, aw, gen)
        step = "check"
        status, det = n1_check(rows, n_ctrl)
        if status != "PASS":
            return status, det, None
        step = "diagnostics"
        return status, det, summarize(rows)
    except Exception as e:  # noqa: BLE001 - any N1-30 failure is a terminal invalidation, never a rerun
        return "INVALID_PIPELINE", {"required": n_ctrl, "exception": {"step": step, "type": type(e).__name__,
                                                                     "message": str(e)[:300]}, "bad": []}, None


def n2_check(rows, wt, idx):
    det, ok = {}, True
    for t in PRIMARY:
        for arm in ("C", "D"):
            if arm == "D" and math.isinf(wt[str(t)]):
                det[f"gain_{arm}_{t}"] = "PASS_BY_IDENTITY (not evidence)"; continue
            b = group_boot(gains(rows, arm, t), idx)
            lo, hi = q(b, N2_Q[0]), q(b, N2_Q[1])
            p = lo <= 0 <= hi; ok &= p; det[f"gain_{arm}_{t}"] = [lo, hi, "PASS" if p else "REJECT"]
        for arm in ("B", "C"):
            k = sum(r["t"][t][arm]["fe"] for r in rows)
            pv = binom_minlike_p(k, len(rows), 0.80)
            p = pv >= N2_ALPHA_BINOM; ok &= p; det[f"fe_{arm}_{t}"] = [k, pv, "PASS" if p else "REJECT"]
    return ("PASS" if ok else "CONTROL_REJECTED"), det


def _wname(w):
    return "inf" if math.isinf(w) else str(w)


def dev_manifest(fam_rows, dev_gain, prefix, n):
    """Section 8: SHA-256 of the ordered group-level development records that calibration consumed.

    Order: family F1..F5, group 1..n, checkpoint ascending, weight in GRID order. Each record binds the
    pre-future retention seal, B's test value and, per weight, the test value and the paired gain (pp) that is
    pooled for selection. Floats are exact (float.hex)."""
    recs = []
    for f in F_FAMS:
        for gi, r in enumerate(fam_rows[f]):
            for t in CHECKPOINTS:
                row, tb = r["t"][t], float(r["t"][t]["B"]["test"])
                recs.append({"family": f, "group": gi + 1, "checkpoint": t, "retention_seal": r["seal"],
                             "test_B": tb.hex(),
                             "weights": [[_wname(w), (tb if math.isinf(w) else float(row[f"D{w}"]["test"])).hex(),
                                          float(dev_gain[t, w, f][gi]).hex()] for w in GRID]})
    doc = {"schema": DEV_MANIFEST_SCHEMA, "prefix": prefix, "groups_per_family": n, "families": list(F_FAMS),
           "checkpoints": list(CHECKPOINTS), "grid": [_wname(w) for w in GRID], "records": recs}
    return hashlib.sha256(json.dumps(doc, sort_keys=True, separators=(",", ":")).encode("ascii")).hexdigest()


def calibrate(prefix=PFX["DEV"], n=N_DEV, gen=None):
    p0, c0 = time.perf_counter(), time.process_time()
    allw = {t: {f"D{w}": w for w in GRID if not math.isinf(w)} for t in CHECKPOINTS}
    fam_rows = {f: collect(f, prefix, n, allw, gen) for f in F_FAMS}
    # one set of paired gains feeds both the weight choice and the manifest
    dev_gain = {(t, w, f): (np.zeros(len(fam_rows[f])) if math.isinf(w) else gains(fam_rows[f], f"D{w}", t))
                for t in CHECKPOINTS for w in GRID for f in F_FAMS}
    chosen, table = {}, {}
    for t in CHECKPOINTS:
        vals = {w: 0.0 if math.isinf(w) else float(np.mean([dev_gain[t, w, f].mean() for f in F_FAMS])) for w in GRID}
        best = max(vals.values())
        chosen[str(t)] = max(w for w in GRID if vals[w] == best)   # ties -> larger w
        table[str(t)] = {_wname(w): vals[w] for w in GRID}
    manifest = dev_manifest(fam_rows, dev_gain, prefix, n)
    _acc("calibration_total", p0, c0)
    return chosen, table, manifest


def confirm(wt, conf_prefix=PFX["CONF"], ctrl_prefix=PFX["CTRL"], n_conf=N_CONF, n_ctrl=N_CTRL,
            boot_conf=BOOT_CONF, boot_n2=BOOT_N2, reps=REPS, gen=None):
    aw = weights_by_t(wt)
    out = {"diagnostics": {}}
    out["N1_check"], out["N1_detail"], n1_diag = n1_stage(ctrl_prefix, n_ctrl, aw, gen)
    if out["N1_check"] != "PASS":
        out["status"] = "INVALID_PIPELINE: halted after N1-30"
        return out
    out["diagnostics"]["N1-30"] = n1_diag
    n2 = collect("N2-30", ctrl_prefix, n_ctrl, aw, gen)
    out["N2_check"], out["N2_detail"] = n2_check(n2, wt, group_indices(boot_n2, reps, n_ctrl))
    out["diagnostics"]["N2-30"] = summarize(n2)
    rows = {f: collect(f, conf_prefix, n_conf, aw, gen) for f in F_FAMS}
    for f in F_FAMS:
        out["diagnostics"][f] = summarize(rows[f])
    idx = strat_indices(boot_conf, reps, 5, n_conf)
    stack = lambda fn: np.vstack([fn(rows[f]) for f in F_FAMS])  # noqa: E731
    GC10, GC20 = stack(lambda r: gains(r, "C", 10)), stack(lambda r: gains(r, "C", 20))
    GD20 = stack(lambda r: gains(r, "D", 20))
    bD, b10, b20 = strat_boot(GC20 - GC10, idx), strat_boot(GC10, idx), strat_boot(GC20, idx)
    bM = strat_boot(GD20 - GC20, idx); bGD = strat_boot(GD20, idx)
    w20 = wt["20"]
    T = {"T1": test_result(bD, "upper"), "T2": test_result(b10, "lower"), "T3": test_result(b20, "upper"),
         "T4": test_result(bM, "lower", structural=(w20 == 3))}
    c10_gate = fe_gate(stack(lambda r: fediff(r, "C", 10)), idx)
    d20_gate = fe_gate(stack(lambda r: fediff(r, "D", 20)), idx)
    g_pass, d_pass = c10_gate["pass"], d20_gate["pass"]
    gd_ci = [q(bGD, 0.025), q(bGD, 0.975)]
    fam_mean = lambda X: float(np.mean([X[i].mean() for i in range(5)]))  # noqa: E731
    out.update({"tests": T,
                "estimates_pp": {"Delta_C": fam_mean(GC20 - GC10), "G_C10": fam_mean(GC10), "G_C20": fam_mean(GC20),
                                 "G_D20": fam_mean(GD20), "M20": fam_mean(GD20 - GC20)},
                "family_estimates_pp": {f: {"Delta_C": float((GC20 - GC10)[i].mean()), "G_C10": float(GC10[i].mean()),
                                            "G_C20": float(GC20[i].mean()), "G_D20": float(GD20[i].mean())}
                                        for i, f in enumerate(F_FAMS)},
                "Delta_C_ci95": [q(bD, 0.025), q(bD, 0.975)],
                "C10_FE_gate": c10_gate,
                "D20_FE_gate": d20_gate,
                "abs_FE": {f"{a}{t}": float(np.mean([np.mean([r["t"][t][a]["fe"] for r in rows[f]]) for f in F_FAMS]))
                           for a in ARMS for t in PRIMARY},
                "G_D20_ci95": gd_ci})
    out["decision"] = decide(T["T1"], T["T2"], T["T3"], g_pass)
    if out["N2_check"] != "PASS":
        out["decision"] = "DESCRIPTIVE_ONLY (CONTROL_REJECTED): " + out["decision"]
    out["attribution_exploratory"] = attribution(w20, T["T4"], gd_ci)
    out["descriptive_mean_gain_pp"] = {str(t): {a: fam_mean(stack(lambda r, a=a, t=t: gains(r, a, t))) for a in ("C", "D")}
                                       for t in CHECKPOINTS}
    pooled = pooled_tie_flags(rows)
    out["threshold_flags"] = {"SMALL_CHANGE_MARGIN": q(bD, 0.025) > -MARGIN_PP,
                              "TIE_SENSITIVE_pooled": pooled,
                              "TIE_SENSITIVE_by_family": {f: {t: out["diagnostics"][f]["t"][t]["TIE_SENSITIVE"]
                                                              for t in ("10", "20")} for f in F_FAMS},
                              "C10_FE_gate_pass": g_pass, "D20_FE_gate_pass": d_pass,
                              "N1_check": out["N1_check"], "N2_check": out["N2_check"]}
    out["status"] = "CONFIRMATION_SEALED"
    return out


def transfer(conf, wt, hold_prefix=PFX["HOLD"], n=N_HOLD, boot=BOOT_H1, reps=REPS, gen=None):
    qualified = conf.get("decision") in ("CROSSOVER CONFIRMED", "DECLINE CONFIRMED, REVERSAL UNRESOLVED")
    if not qualified:
        return {"transfer": "UNRESOLVED", "reason": "no qualified confirmation decline or controls failed", "evaluated": False}
    rows = collect("H1", hold_prefix, n, weights_by_t(wt), gen)
    idx = group_indices(boot, reps, n)
    d = group_boot(gains(rows, "C", 20) - gains(rows, "C", 10), idx)
    lo, hi = q(d, 0.025), q(d, 0.975)
    h_gate = fe_gate(fediff(rows, "C", 10), idx)
    verdict = "AGREES" if (hi < 0 and h_gate["pass"]) else ("DISAGREES" if lo > 0 else "UNRESOLVED")
    return {"transfer": verdict, "Delta_C_ci95": [lo, hi],
            "Delta_C_pp": float((gains(rows, "C", 20) - gains(rows, "C", 10)).mean()),
            "C10_FE_gate": dict(h_gate, reported_separately=True),
            "diagnostics": summarize(rows), "evaluated": True}


class MarkerIncomplete(Exception):
    """The marker was created (and is therefore consumed) but its note could not be written."""


def reserve(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        return False
    try:
        with os.fdopen(fd, "w", encoding="ascii") as f:
            f.write("reserved_utc %s protocol %s\n" % (time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), PROTOCOL_SHA256))
            f.flush(); os.fsync(f.fileno())
    except BaseException as e:
        raise MarkerIncomplete(type(e).__name__) from e
    return True


def code_sha():
    with open(os.path.abspath(__file__), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def file_sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def _write_partial(path, data):
    with open(path, "wb") as f:
        f.write(data); f.flush(); os.fsync(f.fileno())


def presence(path):
    """'present', 'absent' (certain) or 'unknown' (the check itself failed)."""
    try:
        os.lstat(path)
        return "present"
    except FileNotFoundError:
        return "absent"
    except OSError:
        return "unknown"


def write_json(path, obj, run=None):
    """Publish JSON plus sidecar. The final JSON name appears last, so its presence implies a complete pair."""
    data = (json.dumps(obj, indent=2, sort_keys=True, default=lambda o: "inf" if o == math.inf else str(o)) + "\n").encode("utf-8")
    h = hashlib.sha256(data).hexdigest()
    side = path + ".sha256"
    placed = False
    try:
        _write_partial(path + ".partial", data)
        _write_partial(side + ".partial", f"{h}  {os.path.basename(path)}\n".encode("ascii"))
        os.replace(side + ".partial", side); placed = True
        if run is not None:
            run.begin(os.path.basename(path), h)         # digest kept before the rename is attempted
        os.replace(path + ".partial", path)
        if run is not None:
            run.done(os.path.basename(path))
    except BaseException:
        for q_ in [path + ".partial", side + ".partial"] + ([side] if placed and presence(path) == "absent" else []):
            try:
                os.remove(q_)
            except OSError:
                pass
        raise
    return h


def publish(path, obj, run=None):
    """write_json for run outputs; proceeds only if neither name exists for certain."""
    if presence(path) != "absent" or presence(path + ".sha256") != "absent":
        raise FileExistsError("refusing to replace " + os.path.basename(path))
    return write_json(path, obj, run)


# ---------------- terminal execution records (protocol section 9) ----------------
def say(*a):
    """Console output after reservation; a dead console must not turn a published result into a failure."""
    try:
        print(*a, flush=True)
    except (OSError, ValueError):
        pass


RECHECKED, UNRECHECKED = "PUBLISHED_RECHECKED", "PUBLISHED_RECHECK_UNAVAILABLE"
NOT_PUBLISHED, INDETERMINATE = "NOT_PUBLISHED", "INDETERMINATE"
STAGE_FILES = {"CAL": RESULT_FILES[:1], "E1": RESULT_FILES[1:]}


class Run:
    """Publication ledger of one reserved run. `terminal` names the file whose publication completes the stage;
    it is declared before that file's publication starts."""

    def __init__(self, stage):
        self.stage, self.phase, self.terminal, self.out_dir, self.pubs = stage, "reserve_marker", None, None, {}

    def begin(self, name, digest):
        self.pubs[name] = {"sha256": digest, "renamed": False}

    def done(self, name):
        self.pubs[name]["renamed"] = True

    def status(self, name):
        """Publication is claimed only if the final rename returned, or a reread confirms file and sidecar."""
        e = self.pubs.get(name)
        if e is None:
            return {"status": NOT_PUBLISHED, "sha256": None}
        path, h = os.path.join(self.out_dir, name), e["sha256"]
        try:
            at = presence(path)
            if at == "absent" and not e["renamed"]:
                return {"status": NOT_PUBLISHED, "sha256": None}
            if at == "present":
                now = file_sha(path)
                with open(path + ".sha256", encoding="ascii") as f:
                    ok = now == h and f.read().split() == [h, name]
                return {"status": RECHECKED if ok else INDETERMINATE, "sha256": h, "recheck": "MATCH" if ok else "MISMATCH"}
            why = "MISSING" if at == "absent" else "UNAVAILABLE"
        except FileNotFoundError:
            why = "MISSING"
        except Exception as x:  # noqa: BLE001 - a failed reread is never evidence of absence
            why = "UNAVAILABLE: " + type(x).__name__
        st = UNRECHECKED if e["renamed"] and why != "MISSING" else INDETERMINATE
        return {"status": st, "sha256": h, "recheck": why}


def terminal_record(run, exc, marker, meta, stat):
    """stat is the single publication assessment that decided the disposition; it is never sampled again here."""
    try:
        msg = str(exc)[:300]
    except Exception:  # noqa: BLE001
        msg = "<unprintable>"
    where, tb = [], exc.__traceback__
    while tb is not None:
        where.append("%s:%d" % (tb.tb_frame.f_code.co_name, tb.tb_lineno)); tb = tb.tb_next
    pub = {n: {"sha256": x["sha256"], "sidecar_matches": True if x["status"] == RECHECKED else None}
           for n, x in stat.items() if x["status"] in (RECHECKED, UNRECHECKED)}
    rec = {"record_type": "EXECUTION_FAILURE", "stage": run.stage, "phase": run.phase,
           "error": {"type": type(exc).__name__, "message": msg, "location": where[-8:]},
           "scientific_result": None,
           "interpretation": "Execution failure only: not a rejection, not inconclusive, not unresolved; supports no claim.",
           "marker": os.path.basename(marker), "marker_consumed": True, "rerun_permitted": False,
           "published_results": pub, "publication_status": stat, "declared_terminal": run.terminal,
           "recorded_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    if run.stage == "E1":
        c, t = (stat[n]["status"] for n in STAGE_FILES["E1"])
        rec["confirmation"] = {RECHECKED: "STANDS AS SEALED", UNRECHECKED: "STANDS AS SEALED - RECHECK UNAVAILABLE",
                               NOT_PUBLISHED: "NOT PUBLISHED", INDETERMINATE: "PUBLICATION STATUS INDETERMINATE"}[c]
        rec["h1_transfer"] = ("PUBLICATION STATUS INDETERMINATE" if t == INDETERMINATE
                              else "NOT AVAILABLE - EXECUTION_FAILURE")
    rec.update(meta)
    return rec


def fail_terminal(run, exc, marker, meta, stat):
    """Record a catchable failure: output directory, else beside the marker, else console. Returns exit code 3."""
    rec = terminal_record(run, exc, marker, meta, stat)
    for p in ([os.path.join(run.out_dir, TERMINAL_FILE)] if run.out_dir else []) + [marker + ".terminal_error.json"]:
        try:
            h = publish(p, rec)
        except Exception:  # noqa: BLE001 - try the next location
            continue
        say("EXECUTION_FAILURE", run.stage, run.phase, "- terminal record", p, "SHA256", h, "- marker consumed, no rerun.")
        return 3
    text = json.dumps(rec, sort_keys=True)
    say("EXECUTION_FAILURE - TERMINAL RECORD NOT STORED:", text)
    say("RECORD SHA256", hashlib.sha256(text.encode("utf-8")).hexdigest(), "- marker consumed, no rerun.")
    return 3


def run_reserved(stage, marker, refusal, out_dir, meta, body):
    """Reserve the marker, then run body(run). Every catchable failure after reservation is recorded."""
    held, run = False, Run(stage)
    try:
        held = reserve(marker)
        if not held:
            print("REFUSED:", refusal); return 2
        run.phase = "create_output"
        os.makedirs(out_dir); run.out_dir = out_dir
        body(run)
        return 0
    except BaseException as e:  # noqa: BLE001 - includes KeyboardInterrupt
        if not held and not isinstance(e, MarkerIncomplete):
            raise                                        # nothing was reserved
        stat = {n: run.status(n) for n in STAGE_FILES[stage]}   # one assessment for both disposition and record
        end = stat[run.terminal] if run.terminal else {"status": NOT_PUBLISHED}
        if end["status"] in (RECHECKED, UNRECHECKED):    # declared last result published: the stage is complete
            say("COMPLETED", stage, run.terminal, "SHA256", end["sha256"], end["status"])
            return 0
        return fail_terminal(run, e, marker, meta, stat)


def env_ok():
    if sys.version_info[:2] != PYTHON_PIN:
        return "Python %d.%d.x required" % PYTHON_PIN
    if np.__version__ != NUMPY_PIN:
        return "numpy %s != pinned %s" % (np.__version__, NUMPY_PIN)
    return None


def cmd_cal(out_dir, marker=None):
    err = env_ok()
    if err:
        print("REFUSED:", err); return 2
    if os.path.exists(out_dir):
        print("REFUSED: output directory exists"); return 2
    meta = {"protocol_sha256": PROTOCOL_SHA256, "code_sha256": code_sha()}
    return run_reserved("CAL", marker or CAL_MARKER, "CAL marker already reserved (no recalibration)", out_dir, meta,
                        lambda run: _cal_body(out_dir, run))


def _cal_body(out_dir, run):
    run.phase, run.terminal = "calibration", "AR2_CAL_SEAL.json"
    timing_reset()
    t0, c0 = time.perf_counter(), time.process_time()
    chosen, table, manifest = calibrate()
    seal = {"protocol_sha256": PROTOCOL_SHA256, "code_sha256": code_sha(),
            "weights": {k: ("inf" if math.isinf(v) else int(v)) for k, v in chosen.items()},
            "dev_mean_gain_pp_by_weight": table, "dev_manifest_sha256": manifest,
            "dev_manifest_schema": DEV_MANIFEST_SCHEMA,
            "elapsed_s_perf_counter": round(time.perf_counter() - t0, 3),
            "cpu_s_process_time": round(time.process_time() - c0, 3), "timing": timing_report()}
    run.phase = "calibration_seal"
    h = publish(os.path.join(out_dir, "AR2_CAL_SEAL.json"), seal, run)
    say("CAL SEAL SHA256", h, "- commit this digest to Git BEFORE any E1 run.")


def load_seal(path, expected):
    if not os.path.isfile(path):
        return None, "seal missing"
    if file_sha(path) != expected:
        return None, "seal digest does not match externally committed digest"
    with open(path, encoding="utf-8") as f:
        s = json.load(f)
    if s.get("protocol_sha256") != PROTOCOL_SHA256:
        return None, "seal protocol mismatch"
    if s.get("code_sha256") != code_sha():
        return None, "seal code mismatch"
    m = s.get("dev_manifest_sha256")
    if s.get("dev_manifest_schema") != DEV_MANIFEST_SCHEMA or not isinstance(m, str) or not re.fullmatch("[0-9a-f]{64}", m):
        return None, "seal development manifest missing or malformed"
    w = s.get("weights", {})
    if sorted(w) != sorted(str(t) for t in CHECKPOINTS):
        return None, "seal weights incomplete"
    w = {k: (math.inf if v in ("inf", math.inf) else v) for k, v in w.items()}
    if any(v not in GRID for v in w.values()):
        return None, "seal weight outside grid"
    return w, None


def cmd_e1(seal_path, expected, out_dir, marker=None):
    err = env_ok()
    if err:
        print("REFUSED:", err); return 2
    wt, why = load_seal(seal_path, expected)
    if why:
        print("REFUSED:", why); return 2
    if os.path.exists(out_dir):
        print("REFUSED: output directory exists"); return 2
    meta = {"protocol_sha256": PROTOCOL_SHA256, "code_sha256": code_sha(), "cal_seal_sha256": expected}
    return run_reserved("E1", marker or E1_MARKER, "E1 marker already reserved (no rerun)", out_dir, meta,
                        lambda run: _e1_body(wt, expected, out_dir, run))


def _e1_body(wt, expected, out_dir, run):
    run.phase = "confirmation"
    timing_reset()
    t0, c0 = time.perf_counter(), time.process_time()
    conf = confirm(wt)
    invalid = conf["status"].startswith("INVALID")
    run.terminal = "AR2_CONFIRMATION.json" if invalid else "AR2_H1_TRANSFER.json"   # every other outcome writes H1
    conf.update({"protocol_sha256": PROTOCOL_SHA256, "code_sha256": code_sha(), "cal_seal_sha256": expected,
                 "coverage_note": "approximate percentile bootstrap; N2 FE exact binomial",
                 "elapsed_s_perf_counter": round(time.perf_counter() - t0, 3),
                 "cpu_s_process_time": round(time.process_time() - c0, 3), "timing": timing_report()})
    run.phase = "confirmation_seal"
    hc = publish(os.path.join(out_dir, "AR2_CONFIRMATION.json"), conf, run)   # sealed before H1 generation
    if not invalid:
        run.phase = "h1_transfer"
    say("CONFIRMATION SHA256", hc)
    if invalid:
        return
    timing_reset()
    t0, c0 = time.perf_counter(), time.process_time()
    h1 = transfer(conf, wt)
    h1.update({"elapsed_s_perf_counter": round(time.perf_counter() - t0, 3),
               "cpu_s_process_time": round(time.process_time() - c0, 3), "timing": timing_report()})
    h1["confirmation_sha256"] = hc
    run.phase = "h1_seal"
    hh = publish(os.path.join(out_dir, "AR2_H1_TRANSFER.json"), h1, run)
    say("H1 SHA256", hh)


def main(argv):
    if len(argv) == 3 and argv[1] == "cal":
        return cmd_cal(argv[2])
    if len(argv) == 5 and argv[1] == "e1":
        return cmd_e1(argv[2], argv[3].lower(), argv[4])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
