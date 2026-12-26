"""Protocol section 5 report, and the strict schema that keeps it free of prices, dates of events and keys."""
import json
import math
import os
import re

import cp_const as C
import cp_core as X
import cp_decide as D
import cp_stats as S

SCHEMA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "OUTPUT_SCHEMA.json")
STATEMENTS = [
    "The population is retrospective: membership uses bars after the entry.",
    "Every t rests on the untested assumption of negligible covariance between sessions (Protocol 4.2).",
    "No label establishes an economic edge or authorizes trading, a forward test or another run.",
]


def compute(scan, sessions):
    """All report statistics, whatever the decision will be."""
    ev, n_s = scan.events, len(sessions)
    fails = [e for e in ev if e.F]
    holds = [e for e in ev if not e.F]
    sess, fs = [e.s for e in ev], [e.s for e in fails]
    c = [e.B6 for e in fails]
    longs = [e for e in fails if e.d == -1]
    arms = {
        "A": S.arm([e.A for e in ev], sess),
        "B": S.arm([-e.A for e in ev], sess),
        "B6": S.arm([e.B6 for e in ev], sess),
        "C": S.arm(c, fs),
        "H": S.arm([e.B6 for e in holds], [e.s for e in holds]),
        "I0": S.arm([e.I0 for e in fails], fs),
        "I1": S.arm([e.I1 for e in fails], fs),
        "C_LONG_ONLY": S.arm([e.B6 for e in longs], [e.s for e in longs]),
    }
    h1, h2 = S.halves(c, fs, n_s)
    n_g = len(set(fs))
    net = {}
    for kappa in C.KAPPAS:
        y = [v - kappa for v in c]
        a, b = S.halves(y, fs, n_s)
        net[str(kappa)] = dict(S.mean_test(y, fs), first_half=a, second_half=b, trimmed=S.trimmed(y, fs))
    size = S.mean([abs(v) for v in c])
    mae = [e.MAE for e in fails]
    return finite_only({
        "counts": {"sessions": n_s, "usable_sessions": scan.usable, "signals": len(ev) + scan.excluded,
                   "excluded_events": scan.excluded, "events": len(ev), "failures": len(fails), "holds": len(holds),
                   "sessions_with_failure": n_g, "sessions_trimmed": (n_g + 99) // 100},
        "failure_rate": S.mean([1.0 if e.F else 0.0 for e in ev]),
        "arms": arms,
        "contrast": S.contrast_test([e.B6 for e in ev], sess, [e.F for e in ev]),
        "control": dict(S.random_control([e.up for e in fails], arms["C"]["mean"]), draws=C.DRAWS),
        "gross_stability": {"first_half": h1, "second_half": h2, "trimmed": S.trimmed(c, fs)},
        "net": net,
        "mae": {"p50": S.percentile(mae, 500), "p95": S.percentile(mae, 950), "p99": S.percentile(mae, 990)},
        "cost_ratio": {str(k): (S.Undefined("ZERO_DENOMINATOR") if S.defined(size) and size == 0 else
                                k / size if S.defined(size) else size) for k in C.KAPPAS},
    })


def finite_only(x):
    """Last guard before any decision: no nonfinite number survives anywhere in the results."""
    return {k: finite_only(v) for k, v in x.items()} if isinstance(x, dict) else S.finite(x)


def quantities(r):
    """The only values the decision may read."""
    base, stress = r["net"][str(C.KAPPA_BASE)], r["net"][str(C.KAPPA_STRESS)]
    n, g = r["counts"], r["gross_stability"]
    return {"n_sessions": n["sessions"], "n_usable": n["usable_sessions"], "n_fail": n["failures"], "n_hold": n["holds"],
            "C_mean": r["arms"]["C"]["mean"], "C_se": r["arms"]["C"]["se"], "C_t": r["arms"]["C"]["t"],
            "X_mean": r["contrast"]["mean"], "X_se": r["contrast"]["se"], "X_t": r["contrast"]["t"],
            "p975": r["control"]["p975"], "C_h1": g["first_half"], "C_h2": g["second_half"], "C_trim": g["trimmed"],
            "N_mean": base["mean"], "N_se": base["se"], "N_t": base["t"], "N_h1": base["first_half"],
            "N_h2": base["second_half"], "N_trim": base["trimmed"],
            "S_mean": stress["mean"], "S_se": stress["se"], "S_t": stress["t"]}


def evaluate(table, sessions):
    """Bars to (results, decision)."""
    r = compute(X.scan_all(table), sessions)
    return r, D.decide(quantities(r))


def assemble(decision, code_sha, origin, integrity=None, results=None, custody=None):
    return {"schema": "CP001-REPORT-1", "version": C.VERSION, "data_origin": origin, "code_sha256": code_sha,
            "protocol_commit": C.PROTOCOL_COMMIT, "protocol_sha256": C.PROTOCOL_SHA256,
            "stopping_sha256": C.STOPPING_SHA256, "decision": decision, "integrity": integrity, "custody": custody,
            "results": results, "statements": STATEMENTS}


def plain(x):
    if isinstance(x, S.Undefined):
        return repr(x)
    if isinstance(x, dict):
        return {k: plain(v) for k, v in x.items()}
    return [plain(v) for v in x] if isinstance(x, (list, tuple)) else x


def validate(value, schema, root=None):
    """The JSON Schema subset used by OUTPUT_SCHEMA.json. Raises ValueError."""
    root = root or schema
    if "$ref" in schema:
        return validate(value, root["$defs"][schema["$ref"].rsplit("/", 1)[1]], root)
    if "anyOf" in schema:
        for s in schema["anyOf"]:
            try:
                return validate(value, s, root)
            except ValueError:
                pass
        raise ValueError("no alternative matches")
    if "const" in schema:
        if value != schema["const"] or type(value) is not type(schema["const"]):
            raise ValueError("const")
        return
    if "enum" in schema:
        if value not in schema["enum"]:
            raise ValueError("enum")
        return
    kind = schema["type"]
    ok = {"null": value is None, "string": isinstance(value, str), "object": isinstance(value, dict),
          "integer": type(value) is int, "number": type(value) in (int, float) and math.isfinite(value)}[kind]
    if not ok:
        raise ValueError("type")
    if kind == "string" and not re.search(schema["pattern"], value):
        raise ValueError("pattern")
    if kind == "integer" and value < schema.get("minimum", value):
        raise ValueError("minimum")
    if kind == "object":
        if set(value) != set(schema["required"]) or set(value) - set(schema["properties"]):
            raise ValueError("keys")
        for k, v in value.items():
            validate(v, schema["properties"][k], root)


def conform(obj, which):
    """obj itself, if it fits the frozen schema. Raises ValueError."""
    with open(SCHEMA, encoding="ascii") as f:
        root = json.load(f)
    validate(obj, root["$defs"][which], root)
    return obj


def dumps(obj, which="report"):
    """Validated, deterministic bytes. Nothing leaves the program by any other route."""
    return (json.dumps(conform(plain(obj), which), indent=2, sort_keys=True, allow_nan=False) + "\n").encode("ascii")
