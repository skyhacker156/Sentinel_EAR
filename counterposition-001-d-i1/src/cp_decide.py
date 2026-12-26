"""Version C stopping criteria: one total, ordered decision. First match wins; A4 overrides."""
import cp_const as C
from cp_stats import defined, finite

STOP, SUPPORTED, NOCON, VOID, NOEXEC = "STOP", "P_SUPPORTED_GROSS", "NO_CONCLUSION", "VOID", "NO_EXECUTION"
LABELS = {
    "A1": (NOEXEC, "Design verification not PASS by the deadline"),
    "A2": (NOCON, "Data inaccessible"),
    "A3": (NOCON, "Acquisition integrity"),
    "A4": (VOID, "Protocol deviation"),
    "B1": (NOCON, "Data quality"),
    "B2": (STOP, "Insufficient support for reversal after confirmed failure"),
    "B3-V": (NOCON, "Contrast undefined"),
    "B3": (STOP, "Insufficient support for failure-specific information"),
    "B4-V": (NOCON, "Control undefined"),
    "B4": (STOP, "Does not exceed the random-sign benchmark"),
    "B5-V": (NOCON, "Stability undefined"),
    "B5": (STOP, "Unstable"),
    "B6": (SUPPORTED, "P supported (gross)"),
}
COST_LABELS = {
    "C0": "Q not evaluable",
    "C1": "Net return not supported at declared base cost",
    "C2": "Survives base cost; cost-sensitive",
    "C2-V": "Survives base cost; stress not evaluable",
    "C3": "Survives declared stress cost",
}


def scientific(q):
    """Rows B1 to B6. q holds the statistics listed in cp_report.quantities()."""
    if 100 * q["n_usable"] < C.COVER_NUM * q["n_sessions"]:
        return "B1", "COVERAGE"
    if q["n_fail"] < C.MIN_FAILURES:
        return "B1", "FAILURES"
    if not defined(q["C_se"]):
        return "B1", "SE_INVALID"
    if q["C_se"] > C.MAX_SE:
        return "B1", "SE_LARGE"
    if not (defined(q["C_mean"]) and defined(q["C_t"])):
        raise ValueError("no row of Version C covers an undefined mean or t with a valid SE")   # evaluator VOID
    if q["C_mean"] <= 0:
        return "B2", "MEAN"
    if q["C_t"] < C.T_MIN:
        return "B2", "T"
    if q["n_hold"] == 0 or not (defined(q["X_mean"]) and defined(q["X_se"]) and defined(q["X_t"])):
        return "B3-V", "CONTRAST"
    if q["X_mean"] <= 0:
        return "B3", "MEAN"
    if q["X_t"] < C.T_MIN:
        return "B3", "T"
    if not defined(q["p975"]):
        return "B4-V", "CONTROL"
    if not q["C_mean"] > q["p975"]:
        return "B4", "PERCENTILE"
    parts = (("FIRST_HALF", q["C_h1"]), ("SECOND_HALF", q["C_h2"]), ("TRIMMED", q["C_trim"]))
    for name, v in parts:
        if not defined(v):
            return "B5-V", name
    for name, v in parts:
        if v <= 0:
            return "B5", name
    return "B6", "ALL_PASSED"


def cost(q):
    """Rows C0 to C3, only after B6."""
    base = [q[k] for k in ("N_mean", "N_se", "N_t", "N_h1", "N_h2", "N_trim")]
    if not all(map(defined, base)):
        return "C0"
    if q["N_mean"] <= 0 or q["N_t"] < C.T_MIN or q["N_h1"] <= 0 or q["N_h2"] <= 0 or q["N_trim"] <= 0:
        return "C1"
    if not (defined(q["S_mean"]) and defined(q["S_se"]) and defined(q["S_t"])):
        return "C2-V"
    if q["S_mean"] <= 0 or q["S_t"] < C.T_MIN:
        return "C2"
    return "C3"


def decide(q=None, integrity_ok=True, e0_ok=True, design_ok=True, deviations=()):
    """Exactly one row for every input. A failed integrity check means B is never looked at."""
    cause = cost_row = None
    if deviations:
        row, cause = "A4", sorted(deviations)[0]
    elif not design_ok:
        row = "A1"
    elif not e0_ok:
        row = "A2"
    elif not integrity_ok:
        row = "A3"
    else:
        q = {k: finite(v) for k, v in q.items()}
        row, cause = scientific(q)
        if row == "B6":
            cost_row = cost(q)
    cls, text = LABELS[row]
    return {"row": row, "class": cls, "label": text, "cause": cause or "NONE",
            "cost_row": cost_row or "NOT_APPLIED",
            "cost_label": COST_LABELS[cost_row] if cost_row else "Not applied"}


def design_deadline_met(pass_date):
    return pass_date <= C.A1_DEADLINE


def a5_partial(commit_date):
    """A5 is G2' accounting only and never enters decide()."""
    return commit_date > C.A5_DEADLINE
