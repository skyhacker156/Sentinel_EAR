"""AR-MINI-002 implementation of protocol AR-MINI-002-B-C1.

Protocol SHA-256 5397c223b87e8bbec2d9e76ae093aabd85f5b3d905a7fda1174268c1ade49431
(candidate 566e725d6bf4c3f8d4e3b4b3c8b74f95f090988c). Synthetic only.
Statistical coverage is APPROXIMATE (percentile bootstrap); N2 FE tests are exact binomial.

Separate execution paths (single use each, durable per-user markers):
  python -I ar2.py cal <new_out_dir>
  python -I ar2.py e1  <cal_seal.json> <externally_committed_seal_sha256> <new_out_dir>
Tests use only prefixes starting with "AR2FIX" and fixture bootstrap seeds.
"""
import hashlib
import json
import math
import os
import sys
import time

import numpy as np

PROTOCOL_SHA256 = "5397c223b87e8bbec2d9e76ae093aabd85f5b3d905a7fda1174268c1ade49431"
NUMPY_PIN, PYTHON_PIN = "2.5.3", (3, 13)
N_CFG, N_EP, KEEP, W = 100, 50, 20, 5
CHECKPOINTS = (6, 10, 12, 15, 18, 20, 30)
PRIMARY = (10, 20)
GRID = (1, 2, 3, 4, 6, 9, 15, math.inf)
F_FAMS = ("F1", "F2", "F3", "F4", "F5")
SIGMA = {"F1": 0.002, "F2": 0.002, "F3": 0.002, "F4": 0.002, "F5": 0.020}
TEST_SD, CTRL_T, CTRL_PREFIX_SD, CTRL_SD = 0.005, 30, 0.01, 0.002
PFX = {"DEV": "AR2DEV", "CONF": "AR2CONF", "HOLD": "AR2HOLD", "CTRL": "AR2CTRL"}
N_DEV, N_CONF, N_HOLD, N_CTRL = 100, 200, 200, 200
BOOT_CONF, BOOT_N2, BOOT_H1, REPS = 20261219, 20261221, 20261222, 10000
FE_TOL, MARGIN_PP, N2_ALPHA_BINOM = 0.02, 0.10, 0.00625
N2_Q = (0.003125, 0.996875)
MARKER_DIR = os.path.join(os.path.expanduser("~"), ".sentinel_markers")
CAL_MARKER = os.path.join(MARKER_DIR, "AR-MINI-002_%s_CAL.marker" % PROTOCOL_SHA256[:16])
E1_MARKER = os.path.join(MARKER_DIR, "AR-MINI-002_%s_E1.marker" % PROTOCOL_SHA256[:16])
EPOCHS = np.arange(1, N_EP + 1)
IDS20 = list(range(KEEP))


# ---------------- seeds / generators (F1-F5 identical to AR-MINI-001-A-C1) ----------------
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
    """Returns (v, test, m, tie_order). tie_order is a permutation only for N2_30, else None."""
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
    if family in ("N1_30", "N2_30"):
        base_m = base(L["a"], L["tau"], E)
        c = ac - (ac - 0.10) * np.exp(-EPOCHS / tc)
        after = c[CTRL_T - 1] + base_m - base_m[:, CTRL_T - 1:CTRL_T]
        m = np.where(E <= CTRL_T, np.broadcast_to(c, (N_CFG, N_EP)), after)
        noise = CTRL_SD * z
        if family == "N1_30":
            noise[:, :CTRL_T] = 0.0
            tie = None
        else:
            noise[:, :CTRL_T] = CTRL_PREFIX_SD * z[:, :CTRL_T]
            tie = r_tie.permutation(N_CFG)
        v = np.clip(m + noise, 0.0, 1.0)
        return v, m[:, -1] + eta, m, tie
    raise ValueError("unknown family")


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
    """Integer score for finite w; None for w = inf (B)."""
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


def ranker(prefix_copy, weights):
    """Concealment boundary. weights: {'C': 3, 'D': w_t, ...}. Returns retention per arm."""
    if not isinstance(prefix_copy, np.ndarray) or prefix_copy.shape[0] != N_CFG or prefix_copy.shape[1] >= N_EP:
        raise ValueError("ranker accepts only a strict prefix")
    out = {"B": retain(prefix_copy, math.inf)}
    for arm, w in weights.items():
        out[arm] = retain(prefix_copy, w)
    return out


def final_choice(v50, ids, tie_order=None):
    pos = np.arange(N_CFG) if tie_order is None else np.argsort(tie_order)  # position in permutation
    return min(sorted(ids), key=lambda i: (-v50[i], pos[i]))


def diagnostics(prefix, w_by_arm):
    V, S, P, D = features(prefix)
    d = {"distinct_V": int(len(np.unique(V))), "distinct_S": int(len(np.unique(S))),
         "distinct_P": int(len(np.unique(P))), "distinct_D": int(len(np.unique(D))),
         "clipped_prefix": int(((prefix <= 0) | (prefix >= 1)).sum()),
         "retention_tie": {"B": boundary_tie(-V)}}
    for arm, w in w_by_arm.items():
        sc = scores(prefix, w)
        d["retention_tie"][arm] = boundary_tie(-V) if sc is None else boundary_tie(sc)
        if sc is not None:
            d["score_sd_" + arm] = float(np.std(sc)); d["distinct_scores_" + arm] = int(len(np.unique(sc)))
    return d


def evaluate_group(v, test, tie_order, arm_weights_by_t):
    """arm_weights_by_t: {t: {'C':3,'D':w_t,...}}. Seals all retention lists before reading finals/tests."""
    rets, diags = {}, {}
    for t in CHECKPOINTS:
        pref = v[:, :t].copy(); pref.setflags(write=False)
        rets[t] = ranker(pref, arm_weights_by_t[t])
        diags[t] = diagnostics(pref, arm_weights_by_t[t])
    seal = hashlib.sha256(json.dumps({str(t): rets[t] for t in rets}, sort_keys=True).encode()).hexdigest()
    v50 = v[:, -1]                                         # future values read only after the seal
    a_ch = final_choice(v50, range(N_CFG), tie_order)
    top = np.sort(v50)[::-1]
    res = {"seal": seal, "final_tie": bool(top[0] == top[1]), "clipped_after": int(((v <= 0) | (v >= 1)).sum()),
           "t": {}}
    for t in CHECKPOINTS:
        row = {}
        for arm, ids in rets[t].items():
            ch = final_choice(v50, ids, tie_order)
            row[arm] = {"test": float(test[ch]), "fe": int(a_ch not in ids), "ids": ids}
        res["t"][t] = row
    res["diag"] = diags
    return res


# ---------------- statistics ----------------
def strat_indices(seed, reps=REPS, n_fam=5, n=200):
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence(seed).spawn(1)[0])).integers(0, n, (reps, n_fam, n))


def group_indices(seed, reps=REPS, n=200):
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence(seed).spawn(1)[0])).integers(0, n, (reps, n))


def strat_boot(X, idx):
    """X: (n_fam, n) per-group values; equal family weight; returns replicate means."""
    nf = X.shape[0]
    return X[np.arange(nf)[None, :, None], idx].mean(axis=2).mean(axis=1)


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


def gate(boot_fe):
    up = q(boot_fe, 0.95)
    return up <= FE_TOL, up


# ---------------- run helpers ----------------
def weights_by_t(wt):
    return {t: {"C": 3, "D": wt[str(t)]} for t in CHECKPOINTS}


def collect(fam, prefix, n, arm_w, gen=None):
    gen = gen or generate
    rows = []
    for g in range(1, n + 1):
        v, test, _, tie = gen(fam, g, prefix)
        rows.append(evaluate_group(v, test, tie, arm_w))
    return rows


def gains(rows, arm, t):
    return np.array([100.0 * (r["t"][t][arm]["test"] - r["t"][t]["B"]["test"]) for r in rows])


def fediff(rows, arm, t):
    return np.array([r["t"][t][arm]["fe"] - r["t"][t]["B"]["fe"] for r in rows], float)


def n1_check(rows, required):
    if required < 1 or len(rows) != required:
        return "INVALID_PIPELINE", {"rows": len(rows), "required": required}
    bad = 0
    for r in rows:
        for t in CHECKPOINTS:
            row = r["t"][t]
            if any(row[a]["ids"] != IDS20 for a in row) or any(row[a]["test"] != row["B"]["test"] for a in row):
                bad += 1
    return ("PASS" if bad == 0 else "INVALID_PIPELINE"), {"rows": len(rows), "bad_group_checkpoints": bad}


def n2_check(rows, wt, idx):
    det, ok = {}, True
    for t in PRIMARY:
        for arm in ("C", "D"):
            if arm == "D" and math.isinf(wt[str(t)]):
                det[f"gain_{arm}_{t}"] = "PASS_BY_IDENTITY"; continue
            b = gains(rows, arm, t)[idx].mean(axis=1)
            lo, hi = q(b, N2_Q[0]), q(b, N2_Q[1])
            p = lo <= 0 <= hi; ok &= p; det[f"gain_{arm}_{t}"] = [lo, hi, "PASS" if p else "REJECT"]
        for arm in ("B", "C"):
            k = sum(r["t"][t][arm]["fe"] for r in rows)
            pv = binom_minlike_p(k, len(rows), 0.80)
            p = pv >= N2_ALPHA_BINOM; ok &= p; det[f"fe_{arm}_{t}"] = [k, pv, "PASS" if p else "REJECT"]
    return ("PASS" if ok else "CONTROL_REJECTED"), det


def calibrate(prefix=PFX["DEV"], n=N_DEV, gen=None):
    allw = {t: {f"D{w}": w for w in GRID if not math.isinf(w)} for t in CHECKPOINTS}
    fam_rows = {f: collect(f, prefix, n, allw, gen) for f in F_FAMS}
    chosen, table = {}, {}
    for t in CHECKPOINTS:
        vals = {}
        for w in GRID:
            if math.isinf(w):
                vals[w] = 0.0
            else:
                vals[w] = float(np.mean([gains(fam_rows[f], f"D{w}", t).mean() for f in F_FAMS]))
        best = max(vals.values())
        chosen[str(t)] = max(w for w in GRID if vals[w] == best)   # ties -> larger w
        table[str(t)] = {("inf" if math.isinf(w) else str(w)): vals[w] for w in GRID}
    manifest = hashlib.sha256(json.dumps({f: [r["seal"] for r in fam_rows[f]] for f in F_FAMS}).encode()).hexdigest()
    return chosen, table, manifest


def confirm(wt, conf_prefix=PFX["CONF"], ctrl_prefix=PFX["CTRL"], n_conf=N_CONF, n_ctrl=N_CTRL,
            boot_conf=BOOT_CONF, boot_n2=BOOT_N2, reps=REPS, gen=None):
    aw = weights_by_t(wt)
    out = {}
    n1 = collect("N1_30", ctrl_prefix, n_ctrl, aw, gen)
    out["N1_check"], out["N1_detail"] = n1_check(n1, n_ctrl)
    if out["N1_check"] != "PASS":
        out["status"] = "INVALID_PIPELINE: halted after N1_30"
        return out
    n2 = collect("N2_30", ctrl_prefix, n_ctrl, aw, gen)
    out["N2_check"], out["N2_detail"] = n2_check(n2, wt, group_indices(boot_n2, reps, n_ctrl))
    rows = {f: collect(f, conf_prefix, n_conf, aw, gen) for f in F_FAMS}
    idx = strat_indices(boot_conf, reps, 5, n_conf)
    stack = lambda fn: np.vstack([fn(rows[f]) for f in F_FAMS])  # noqa: E731
    GC10, GC20 = stack(lambda r: gains(r, "C", 10)), stack(lambda r: gains(r, "C", 20))
    GD20 = stack(lambda r: gains(r, "D", 20))
    bD, b10, b20 = strat_boot(GC20 - GC10, idx), strat_boot(GC10, idx), strat_boot(GC20, idx)
    bM = strat_boot(GD20 - GC20, idx); bGD = strat_boot(GD20, idx)
    w20 = wt["20"]
    T = {"T1": test_result(bD, "upper"), "T2": test_result(b10, "lower"), "T3": test_result(b20, "upper"),
         "T4": test_result(bM, "lower", structural=(w20 == 3))}
    g_pass, g_up = gate(strat_boot(stack(lambda r: fediff(r, "C", 10)), idx))
    d_pass, d_up = gate(strat_boot(stack(lambda r: fediff(r, "D", 20)), idx))
    obs_fe = float(np.mean([fediff(rows[f], "C", 10).mean() for f in F_FAMS]))
    gd_ci = [q(bGD, 0.025), q(bGD, 0.975)]
    out.update({"tests": T, "estimates_pp": {"Delta_C": float(np.mean([(GC20 - GC10)[i].mean() for i in range(5)])),
                                             "G_C10": float(np.mean([GC10[i].mean() for i in range(5)])),
                                             "G_C20": float(np.mean([GC20[i].mean() for i in range(5)]))},
                "Delta_C_ci95": [q(bD, 0.025), q(bD, 0.975)],
                "SMALL_CHANGE_MARGIN": q(bD, 0.025) > -MARGIN_PP,
                "C10_FE_gate": {"pass": g_pass, "upper95": g_up, "observed_diff": obs_fe,
                                "failure_type": None if g_pass else ("observed_breach" if obs_fe > FE_TOL else "uncertain_bound")},
                "D20_FE_gate": {"pass": d_pass, "upper95": d_up},
                "abs_FE": {f"{a}{t}": float(np.mean([np.mean([r["t"][t][a]["fe"] for r in rows[f]]) for f in F_FAMS]))
                           for a in ("B", "C", "D") for t in PRIMARY},
                "G_D20_ci95": gd_ci})
    out["decision"] = decide(T["T1"], T["T2"], T["T3"], g_pass)
    if out["N2_check"] != "PASS":
        out["decision"] = "DESCRIPTIVE_ONLY (CONTROL_REJECTED): " + out["decision"]
    out["attribution_exploratory"] = attribution(w20, T["T4"], gd_ci)
    out["descriptive"] = {str(t): {a: float(np.mean([gains(rows[f], a, t).mean() for f in F_FAMS])) for a in ("C", "D")}
                          for t in CHECKPOINTS}
    rt = {str(t): {a: float(np.mean([np.mean([r["diag"][t]["retention_tie"][a] for r in rows[f]]) for f in F_FAMS]))
                   for a in ("B", "C", "D")} for t in CHECKPOINTS}
    out["tie_diagnostics"] = {"retention_tie_share": rt,
                              "TIE_SENSITIVE": {str(t): any(v > 0.05 for v in rt[str(t)].values()) for t in PRIMARY},
                              "final_tie_share": float(np.mean([np.mean([r["final_tie"] for r in rows[f]]) for f in F_FAMS]))}
    out["status"] = "CONFIRMATION_SEALED"
    return out


def transfer(conf, wt, hold_prefix=PFX["HOLD"], n=N_HOLD, boot=BOOT_H1, reps=REPS, gen=None):
    qualified = conf.get("decision") in ("CROSSOVER CONFIRMED", "DECLINE CONFIRMED, REVERSAL UNRESOLVED")
    if not qualified:
        return {"transfer": "UNRESOLVED", "reason": "no qualified confirmation decline or controls failed", "evaluated": False}
    rows = collect("H1", hold_prefix, n, weights_by_t(wt), gen)
    idx = group_indices(boot, reps, n)
    d = (gains(rows, "C", 20) - gains(rows, "C", 10))[idx].mean(axis=1)
    lo, hi = q(d, 0.025), q(d, 0.975)
    gp, gu = gate(fediff(rows, "C", 10)[idx].mean(axis=1))
    verdict = "AGREES" if (hi < 0 and gp) else ("DISAGREES" if lo > 0 else "UNRESOLVED")
    return {"transfer": verdict, "Delta_C_ci95": [lo, hi], "C10_FE_gate": {"pass": gp, "upper95": gu}, "evaluated": True}


# ---------------- markers, seals, CLI ----------------
def reserve(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        return False
    with os.fdopen(fd, "w", encoding="ascii") as f:
        f.write("reserved_utc %s protocol %s\n" % (time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), PROTOCOL_SHA256))
    return True


def code_sha():
    with open(os.path.abspath(__file__), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def file_sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def write_json(path, obj):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=2, sort_keys=True, default=lambda o: "inf" if o == math.inf else str(o))
        f.write("\n")
    h = file_sha(path)
    with open(path + ".sha256", "w", encoding="ascii", newline="\n") as f:
        f.write(f"{h}  {os.path.basename(path)}\n")
    return h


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
    if not reserve(marker or CAL_MARKER):
        print("REFUSED: CAL marker already reserved (no recalibration)"); return 2
    os.makedirs(out_dir)
    t0, c0 = time.perf_counter(), time.process_time()
    chosen, table, manifest = calibrate()
    seal = {"protocol_sha256": PROTOCOL_SHA256, "code_sha256": code_sha(),
            "weights": {k: ("inf" if math.isinf(v) else int(v)) for k, v in chosen.items()},
            "dev_mean_gain_pp_by_weight": table, "dev_manifest_sha256": manifest,
            "elapsed_s_perf_counter": round(time.perf_counter() - t0, 3),
            "cpu_s_process_time": round(time.process_time() - c0, 3)}
    h = write_json(os.path.join(out_dir, "AR2_CAL_SEAL.json"), seal)
    print("CAL SEAL SHA256", h, "- commit this digest to Git BEFORE any E1 run.")
    return 0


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
    if not reserve(marker or E1_MARKER):
        print("REFUSED: E1 marker already reserved (no rerun)"); return 2
    os.makedirs(out_dir)
    t0, c0 = time.perf_counter(), time.process_time()
    conf = confirm(wt)
    conf.update({"protocol_sha256": PROTOCOL_SHA256, "code_sha256": code_sha(), "cal_seal_sha256": expected,
                 "coverage_note": "approximate percentile bootstrap; N2 FE exact binomial",
                 "elapsed_s_perf_counter": round(time.perf_counter() - t0, 3),
                 "cpu_s_process_time": round(time.process_time() - c0, 3)})
    hc = write_json(os.path.join(out_dir, "AR2_CONFIRMATION.json"), conf)   # sealed before H1 generation
    print("CONFIRMATION SHA256", hc)
    if conf["status"].startswith("INVALID"):
        return 0
    h1 = transfer(conf, wt)
    h1["confirmation_sha256"] = hc
    print("H1 SHA256", write_json(os.path.join(out_dir, "AR2_H1_TRANSFER.json"), h1))
    return 0


def main(argv):
    if len(argv) == 3 and argv[1] == "cal":
        return cmd_cal(argv[2])
    if len(argv) == 5 and argv[1] == "e1":
        return cmd_e1(argv[2], argv[3].lower(), argv[4])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
