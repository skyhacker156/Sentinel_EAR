"""Mutation check: each deliberate fault in the code must make test_c2.py, test_c1.py or test_quick.py fail. Run: python -I -B tests/mutation.py"""
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Left out: dtype int64 -> int32. With NumPy 2.2.6 and a range of two values both give the same stream, so nothing changes.
M = [  # file, original, fault
    ("cp_calendar", "d.weekday() < 5", "d.weekday() < 6"), ("cp_calendar", '| set(cal["early_closes"])', ""),
    ("cp_calendar", "sec // 60 - 570", "sec // 60 - 569"), ("cp_calendar", "23, 59)))", "23, 58)))"),
    ("cp_core", "missing <= C.MAX_MISSING", "missing < C.MAX_MISSING"), ("cp_core", "bars[C.LATE_BAR_M:]", "bars[C.LATE_BAR_M - 1:]"),
    ("cp_core", "k <= C.K_LAST", "k < C.K_LAST"), ("cp_core", "gap[k + 1] - gap[k - C.LOOKBACK]", "gap[k] - gap[k - C.LOOKBACK]"),
    ("cp_core", "gap[k + 1] - gap[k - C.LOOKBACK]", "gap[k + 1] - gap[k - C.LOOKBACK + 1]"),
    ("cp_core", "prior = bars[k - C.LOOKBACK:k]", "prior = bars[k - C.LOOKBACK:k + 1]"),
    ("cp_core", "prior = bars[k - C.LOOKBACK:k]", "prior = bars[k - C.LOOKBACK + 1:k]"),
    ("cp_core", "close > upper", "close >= upper"), ("cp_core", "close < lower", "close <= lower"),
    ("cp_core", "gap[k + C.EXIT + 1] - gap[k + 1]", "gap[k + C.EXIT] - gap[k + 1]"),
    ("cp_core", "excluded += 1\n            k += C.STRIDE", "excluded += 1\n            k += 1"),
    ("cp_core", "k += C.STRIDE                          #", "k += C.STRIDE - 1  #"),
    ("cp_core", "- lvl) < 0", "- lvl) <= 0"), ("cp_core", "bars[k + C.CONFIRM][3]", "bars[k + C.CONFIRM + 1][3]"),
    ("cp_core", "bars[k + C.ENTRY][0], bars", "bars[k + C.ENTRY - 1][0], bars"), ("cp_core", "bars[k + C.EXIT][3]", "bars[k + C.EXIT - 1][3]"),
    ("cp_core", "/ entry * 1e4", "/ exit_ * 1e4"), ("cp_core", "bars[k:k + C.CONFIRM + 1]", "bars[k:k + C.CONFIRM + 2]"),
    ("cp_core", "bars[k + C.ENTRY:k + C.EXIT + 1]", "bars[k + C.ENTRY - 1:k + C.EXIT + 1]"), ("cp_core", "bars[k + 2][0]", "bars[k + 1][0]"),
    ("cp_core", "rho(entry, last, 1)", "rho(entry, last, -1)"),
    ("cp_stats", "se <= C.SE_ZERO", "se < C.SE_ZERO"), ("cp_stats", "by.setdefault(s, []).append(p)", "by.setdefault(len(by), []).append(p)"),
    ("cp_stats", "else -(y - mh) / len(h)", "else (y - mh) / len(h)"), ("cp_stats", "/ len(c) if f", "/ len(ys) if f"),
    ("cp_stats", "(len(x) - 1) * permille", "len(x) * permille"), ("cp_stats", "default_rng(C.SEED)", "default_rng(C.SEED + 1)"),
    ("cp_stats", "(2 * r - 1)", "(1 - 2 * r)"), ("cp_stats", "x < mean_c", "x <= mean_c"),
    ("cp_stats", "(n_sessions + 1) // 2", "n_sessions // 2"), ("cp_stats", "s < cut]", "s <= cut]"), ("cp_stats", "(-sums[s], s)", "(-sums[s], -s)"),
    ("cp_stats", "(-sums[s], s)", "(sums[s], s)"), ("cp_stats", "(len(order) + 99) // 100", "len(order) // 100"), ("cp_stats", "if y > 0 else 0.0", "if y >= 0 else 0.0"),
    ("cp_decide", '< C.COVER_NUM * q["n_sessions"]', '<= C.COVER_NUM * q["n_sessions"]'), ("cp_decide", '< C.MIN_FAILURES', '<= C.MIN_FAILURES'),
    ("cp_decide", '> C.MAX_SE', '>= C.MAX_SE'), ("cp_decide", 'q["C_mean"] <= 0', 'q["C_mean"] < 0'), ("cp_decide", 'q["C_t"] < C.T_MIN', 'q["C_t"] <= C.T_MIN'),
    ("cp_decide", 'q["n_hold"] == 0 or ', ''), ("cp_decide", 'q["X_mean"] <= 0', 'q["X_mean"] < 0'), ("cp_decide", 'q["X_t"] < C.T_MIN', 'q["X_t"] <= C.T_MIN'),
    ("cp_decide", 'not q["C_mean"] > q["p975"]', 'not q["C_mean"] >= q["p975"]'), ("cp_decide", "if v <= 0:", "if v < 0:"),
    ("cp_decide", 'q["N_mean"] <= 0', 'q["N_mean"] < 0'), ("cp_decide", 'q["N_t"] < C.T_MIN or ', ''), ("cp_decide", 'q["N_h1"] <= 0 or ', ''),
    ("cp_decide", 'q["N_h2"] <= 0 or ', ''), ("cp_decide", ' or q["N_trim"] <= 0', ''), ("cp_decide", 'q["S_mean"] <= 0 or ', ''), ("cp_decide", ' or q["S_t"] < C.T_MIN', ''),
    ("cp_decide", "if deviations:", "if deviations and integrity_ok:"), ("cp_decide", "elif not integrity_ok:", "elif not integrity_ok and q:"),
    ("cp_integrity", "len(sent) <= C.MAX_REQUESTS", "len(sent) < C.MAX_REQUESTS"), ("cp_integrity", "len(sent) <= C.MAX_REQUESTS and ", ""),
    ("cp_integrity", " and len(set(keys)) == len(keys)", ""), ("cp_integrity", "p[1] + 60", "p[1]"), ("cp_integrity", "t > prev", "t >= prev"),
    ("cp_integrity", "whole and t % 60 == 0", "t % 60 == 0"), ("cp_integrity", "whole and t % 60 == 0", "whole"), ("cp_integrity", "lo <= t <= hi", "lo <= t"),
    ("cp_integrity", "0 <= m < C.MINUTES", "0 <= m <= C.MINUTES"), ("cp_integrity", "0 <= m < C.MINUTES", "-1 <= m < C.MINUTES"), ("cp_integrity", "v > 0", "v >= 0"),
    ("cp_integrity", "l <= min(o, c) and ", ""), ("cp_integrity", " and max(o, c) <= h", ""), ("cp_integrity", "isinstance(x, bool) or ", ""),
    ("cp_integrity", "ok2 = ok2 and token is None", "pass"), ("cp_integrity", 'r["params"].get("page_token") == token', "True"),
    ("cp_integrity", "if hashlib.sha256(body).hexdigest() != sha:", "if False:"), ("cp_integrity", 'a["status"] == 200', "True"),
    ("cp_integrity", "set(bars) - {C.SYMBOL}", "False"), ("cp_integrity", 'n["sessions_without_bars"] == 0', 'True'), ("cp_integrity", 'n["bad_bars"] == 0', "True"),
    ("cp_acquire", "self.count >= C.MAX_REQUESTS", "self.count > C.MAX_REQUESTS"), ("cp_acquire", "if status != 200:", "if status == 403:"),
    ("cp_acquire", 'if state != "COMPLETE" or guard.tripped:', "if False:"), ("cp_acquire", 'any(p.get(k) != v for k, v in fixed.items())', "False"),
    ("cp_main", "os.O_CREAT | os.O_EXCL", "os.O_CREAT"), ("cp_main", 'if rec["CODE_SHA256"] != code:', "if False:"), ("cp_main", "len(rec) != len(pairs) or ", ""),
    ("cp_main", "env.pop(\"APCA_API_SECRET_KEY\"", "env.get(\"APCA_API_SECRET_KEY\""), ("cp_main", 'if sub + "/" + name not in listed:', "if False:"),
    ("cp_main", "        if not same_code(identity, code):\n            results", "        if False:\n            results"), ("cp_main", '["overall"] != "PASS" or', '["overall"] == "x" or'), ("cp_main", 'rec["INTEGRITY_SHA256"], code', '"0", code'),
    ("cp_main", "except BaseException:                      # includes", "except Exception:  # includes"),
    ("cp_report", "set(value) != set(schema[\"required\"]) or ", ""),
    ("cp_report", "[v - kappa for v in c]", "[v + kappa for v in c]"), ("cp_report", "if not e.F]", "if True]"), ("cp_report", "e.d == -1", "e.d == 1"),
    ("cp_report", "[-e.A for e in ev]", "[e.A for e in ev]"), ("cp_report", "S.arm([e.I0 for", "S.arm([e.I1 for"),
    ("cp_report", "len(ev) + scan.excluded", "len(ev)"), ("cp_integrity", "lo <= t <= hi", "t <= hi"),
    # Version D
    ("cp_acquire", 'not C.WINDOW[0] <= p.get("start", "")', 'not p.get("start", "")'), ("cp_acquire", 'p.get("end", "") <= C.WINDOW[1]', 'p.get("end", "")'),
    ("cp_acquire", 'p.get("start", "") <= p.get("end", "")', 'p.get("end", "")'), ("cp_const", "04:59:00Z", "05:00:00Z"), ("cp_const", "MAX_REQUESTS = 324", "MAX_REQUESTS = 325"),
    ("cp_const", '"2016-01-04", "2024-12-31"', '"2016-01-04", "2025-01-01"'),
    # E1-C1
    ("cp_acquire", "if key in self.sent:", "if False:"), ("cp_acquire", 'key = (p.get("start"), p.get("end"), p.get("page_token"))', 'key = p.get("page_token")'),
    ("cp_acquire", "self.sent.add(key)", "self.sent = {key}"), ("cp_acquire", " or guard.tripped:", ":"), ("cp_acquire", "I.strict_json(body)", "pass"),
    ("cp_integrity", ", parse_constant=_constant", ""), ("cp_integrity", ", parse_float=_finite", ""), ("cp_integrity", 'body.decode("utf-8")', "body"),
    ("cp_integrity", "object_pairs_hook=_no_duplicates, ", ""), ("cp_integrity", "if sha is not None and", "if False and"), ("cp_integrity", 'data.count(b"\\n")', "0"),
    ("cp_stats", "if len(by) < 2:", "if False:"), ("cp_stats", "is want}) < 2 for want", "is want}) < 1 for want"), ("cp_stats", "if all(len({s for", "if any(len({s for"),
    ("cp_stats", "return finite(x[i] + rem", "return (x[i] + rem"), ("cp_stats", "if not all(map(math.isfinite, ys)):", "if False:"),
    ("cp_report", "    return finite_only({", "    return dict({"), ("cp_decide", "q = {k: finite(v) for k, v in q.items()}", "pass"),
    ("cp_decide", 'if not (defined(q["C_mean"]) and defined(q["C_t"])):', "if False:"),
    ("cp_main", 's["terminal"] is not None or ', ""), ("cp_main", 'I.read_log(p("REQUEST_LOG.jsonl"), s["custody"]["request_log_sha256"])', 'I.read_log(p("REQUEST_LOG.jsonl"))'),
    ("cp_main", "    if not same_code(identity, code):\n        raise", "    if False:\n        raise"),
    ("cp_main", '[] if same_code(identity, code) else ["CODE_CHANGED"]', "[]"), ("cp_main", '[] if last == custody else ["CUSTODY_BROKEN"]', "[]"),
    ("cp_main", "(11 if deviations else 0 if ok else 10)", "(0 if ok else 10)"), ("cp_main", 'custody["request_log_sha256"]),\n', "None),\n"),
    # E1-C2
    ("cp_main", "if hashlib.sha256(data).hexdigest() != digest:", "if False:"),
    ("cp_main", "if hashlib.sha256(data).hexdigest() != digest:", 'if sha(os.path.join(base, "INTEGRITY_SUMMARY.json")) != digest:'),
    ("cp_main", 'custody = summary["custody"]', 'custody = json.load(open(os.path.join(base, "INTEGRITY_SUMMARY.json")))["custody"]'),
    ("cp_main", 'R.conform(I.strict_json(data), "integrity_summary")', "json.loads(data)"), ("cp_main", 'R.conform(I.strict_json(data), "integrity_summary")', "I.strict_json(data)"),
    ("cp_main", ' or s["custody"] is None', ""), ("cp_main", 'if not I.pages_match(p("raw"), log):', "if False:"),
    ("cp_main", 'if integrity != summary["integrity"]:', "if table is None:"), ("cp_main", 'if integrity != summary["integrity"]:', "if False:"),
    ("cp_main", '(11 if decision["row"] == "A4" else 0)', "0"), ("cp_main", "        return s\n", "        return rec\n"),
    ("cp_integrity", "!= got.get(r[\"seq\"]):", "== 0:"), ("cp_integrity", "    except OSError:\n        return False\n", "    except OSError:\n        return True\n"),
    ("cp_integrity", '        raise CustodyBroken("request log")\n    if sha', "        raise\n    if sha"),
    ("cp_report", '    validate(obj, root["$defs"][which], root)\n', ""),
]


def run(item):
    i, (name, old, new) = item
    tmp = tempfile.mkdtemp()
    try:
        pkg = os.path.join(tmp, "p")
        shutil.copytree(ROOT, pkg)
        path = os.path.join(pkg, "src", name + ".py")
        with open(path, encoding="ascii") as f:
            text = f.read()
        if text.count(old) < 1:
            return i, name, old, new, "NOT FOUND"
        with open(path, "w", encoding="ascii") as f:
            f.write(text.replace(old, new, 1))
        # Drop the golden-digest test: a fault must be caught by a test that states the rule.
        tests = os.path.join(pkg, "tests", "test_quick.py")
        with open(tests, encoding="ascii") as f:
            text = f.read()
        with open(tests, "w", encoding="ascii") as f:
            f.write(text.replace("def test_golden_report", "def skip_golden_report"))
        for t in (os.path.join(pkg, "tests", "test_c2.py"), os.path.join(pkg, "tests", "test_c1.py"), tests):
            if subprocess.run([sys.executable, "-I", "-B", t, "-f"], capture_output=True).returncode:
                return i, name, old, new, "killed"
        return i, name, old, new, "SURVIVED"
    finally:
        shutil.rmtree(tmp)


if __name__ == "__main__":
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        res = list(pool.map(run, enumerate(M, 1)))
    for i, name, old, new, state in res:
        print("%3d %-9s %-13s %r -> %r" % (i, state, name, old, new))
    bad = [r for r in res if r[4] != "killed"]
    print("%d faults, %d detected, %d not" % (len(res), len(res) - len(bad), len(bad)))
    sys.exit(bool(bad))
