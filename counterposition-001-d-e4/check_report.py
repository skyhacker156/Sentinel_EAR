"""Checks the published REPORT.json from its own numbers and the frozen decision code. No price data. Usage: python -I -B check_report.py"""
import hashlib, json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); D1 = os.path.join(H, "..", "counterposition-001-d-i1")
sys.path[:0] = [os.path.join(D1, "src"), os.path.join(D1, "vendor")]
import cp_decide as D, cp_integrity as I, cp_report as R
raw = open(os.path.join(H, "evidence", "REPORT.json"), "rb").read()
r = R.conform(I.strict_json(raw), "report") if "report" in json.load(open(os.path.join(D1, "data", "OUTPUT_SCHEMA.json")))["$defs"] else I.strict_json(raw)
x, a, n = r["results"], r["results"]["arms"], r["results"]["counts"]
C, H_, near = a["C"], a["H"], lambda p, q: math.isclose(p, q, rel_tol=1e-9, abs_tol=1e-9)
E3 = json.load(open(os.path.join(H, "..", "counterposition-001-d-e3", "evidence", "INTEGRITY_SUMMARY.json")))
q = {"n_sessions": n["sessions"], "n_usable": n["usable_sessions"], "n_fail": n["failures"], "n_hold": n["holds"],
     "C_mean": C["mean"], "C_se": C["se"], "C_t": C["t"], "X_mean": x["contrast"]["mean"], "X_se": x["contrast"]["se"], "X_t": x["contrast"]["t"],
     "p975": x["control"]["p975"], "C_h1": x["gross_stability"]["first_half"], "C_h2": x["gross_stability"]["second_half"], "C_trim": x["gross_stability"]["trimmed"]}
for k, p in (("N", "1.0"), ("S", "2.0")):
    q.update({k + "_mean": x["net"][p]["mean"], k + "_se": x["net"][p]["se"], k + "_t": x["net"][p]["t"]})
q.update({"N_h1": x["net"]["1.0"]["first_half"], "N_h2": x["net"]["1.0"]["second_half"], "N_trim": x["net"]["1.0"]["trimmed"]})
checks = {
    "report digest": hashlib.sha256(raw).hexdigest() == "40e40ed258865f9a4c8e89d2cc50d17be51becb687c02490d05f4a3e6afc6f7a",
    "integrity and custody equal E3": r["integrity"] == E3["integrity"] and r["custody"] == E3["custody"],
    "frozen decision code gives the same verdict": D.decide(q) == r["decision"],
    "failures + holds = events; events + excluded = signals": n["failures"] + n["holds"] == n["events"] and n["events"] + n["excluded_events"] == n["signals"],
    "B1 passed: coverage, failures, SE": 100 * n["usable_sessions"] >= 98 * n["sessions"] and n["failures"] >= 3000 and C["se"] <= 0.5,
    "t = mean / SE in every arm": all(near(v["mean"] / v["se"], v["t"]) for v in a.values()),
    "contrast = C - H": near(C["mean"] - H_["mean"], x["contrast"]["mean"]),
    "B6 is the weighted mean of C and H": near((C["mean"] * C["n"] + H_["mean"] * H_["n"]) / n["events"], a["B6"]["mean"]),
    "net = C - cost": all(near(C["mean"] - float(k), v["mean"]) for k, v in x["net"].items()),
    "B = -A": near(a["A"]["mean"], -a["B"]["mean"])}
for k, v in checks.items(): print("ok  " if v else "FAIL", k)
print("coverage %.2f%%" % (100 * n["usable_sessions"] / n["sessions"])); sys.exit(not all(checks.values()))
