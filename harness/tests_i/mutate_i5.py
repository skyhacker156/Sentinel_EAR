"""Strike I-3 .. I-7 mutation check on a scratch copy of harness/."""
import os, shutil, subprocess, sys, tempfile, datetime
SRC = sys.argv[1]
M = [
 ("I2-G01 404 count not reset", "sl_pt_001i/lifecycle.py", "            self.nf.pop(coid, None)                                         # consecutive count resets\n", ""),
 ("I2-G01 truncation ignored", "sl_pt_001i/lifecycle.py", "        truncated = len(rows) >= limit\n", "        truncated = False\n"),
 ("I2-G02 session count not restored", "sl_pt_001i/lifecycle.py", "                        self.session_entries += 1\n", "                        pass\n"),
 ("I2-G02 halt not journaled", "sl_pt_001i/lifecycle.py", '            self.journal.append("LEDGER_HALT", {"coid": coid, "why": str(e)})       # durable across restart\n', ""),
 ("I2-G02 auth state not restored", "sl_pt_001i/lifecycle.py", '                self.auth_state[b["auth_id"]] = "CONSUMED"\n', ""),
 ("I2-G03 recorded body not compared", "sl_pt_001i/lifecycle.py", "recs[0] == a.body() and ", ""),
 ("I2-G03 policy identity skipped", "sl_pt_001i/lifecycle.py", 'if p.policy_digest != pol.digest() or a.policy_digest != pol.digest(): f.append', 'if False: f.append'),
 ("I2-G04 closure on DUST", "sl_pt_001i/lifecycle.py", '(not rec and st == "FLAT")', '(not rec and st in ("FLAT", "DUST"))'),
 ("I2-G04 increment ignored", "sl_pt_001i/ledger.py", 'return "SELLABLE" if floor_to(self.held_btc, Fraction(qty_increment)) >= Fraction(min_order_size)', 'return "SELLABLE" if self.held_btc >= Fraction(min_order_size)'),
 ("I2-G05 duplicate BTC rows aggregated", "sl_pt_001i/broker.py", "    if n > 1:\n", "    if False:\n"),
 ("I2-G06 completed without exit", "sl_pt_001i/operational.py", 'elif filled["EXIT"] > 0 and end == "FLAT"', 'elif end == "FLAT"'),
 ("I2-G07 code not required", "sl_pt_001i/broker.py", "and (h, code) in RECOGNISED_REJECTIONS", "and h in (403, 422) or h in (403, 422)"),
 ("C missing token = complete", "sl_pt_001i/acquisition.py", 'status = "INCOMPLETE_TOKEN_MISSING"; break', 'status = "COMPLETE"; break'),
 ("C conflicts ignored", "sl_pt_001i/acquisition.py", '"INVALID" if (off or bad or conf.get(s)) else', '"INVALID" if (off or bad) else'),
 ("C invalid values ignored", "sl_pt_001i/acquisition.py", "        bad = sum(1 for b in bars if not _bar_valid(b))\n", "        bad = 0\n"),
 ("A creds to every host", "sl_pt_001i/transport.py", "        if host == PAPER_HOST:\n            hdrs.update(self._cred)", "        if True:\n            hdrs.update(self._cred)"),
 ("A redirect accepted as OK", "sl_pt_001i/transport.py", '        return "REDIRECT_REFUSED"', '        return "OK"'),
 ("A short body accepted", "sl_pt_001i/transport.py", "                    complete = False\n            except http.client.IncompleteRead", "                    pass\n            except http.client.IncompleteRead"),
 ("A live host admitted", "sl_pt_001i/transport.py", '        raise EndpointRefused("LIVE host refused: paper only")', '        return PAPER_HOST'),
 ("A probe 404 not required", "sl_pt_001i/preflight.py", 'chk("never-used COID returns NOT_FOUND", r.cls == "NOT_FOUND",', 'chk("never-used COID returns NOT_FOUND", True,'),
 ("A out-in-repo allowed", "sl_pt_001i/preflight.py", '    if nr == root or nr.startswith(root + os.sep):\n', '    if False:\n'),
 ("A multiplier not checked", "sl_pt_001i/preflight.py", 'acct.get("multiplier") in ("1", 1) and ', ''),
 ("S5 B may cite history", "sl_pt_001i/longitudinal.py", '    if comparator == "B" and history_refs:\n', '    if False:\n'),
 ("I4 late assessment admissible", "sl_pt_001i/longitudinal.py", '    if int(a["committed_ns"]) > deadline_ns:\n', '    if False:\n'),
 ("I4 common package not required", "sl_pt_001i/longitudinal.py", '    if {"kind": "COMMON_PACKAGE", "digest": package_digest} not in a["information_supplied"]:\n', '    if False:\n'),
 ("I4 exposure not required", "sl_pt_001i/longitudinal.py", 'and not a["uncontrolled_exposure"].strip():', 'and False:'),
 ("I4 tally on scan-referenced outcomes", "sl_pt_001i/longitudinal.py", '    if comparison_record.get("evaluation_start_ns") != long_rec["evaluation_start_ns"]:\n', '    if False:\n'),
 ("I4 reference not reset at deadline", "sl_pt_001i/longitudinal.py", '            m["reference_close"] = done[-1][4]\n', '            pass\n'),
 ("S5 tamper undetected", "sl_pt_001i/longitudinal.py", '        if _digest(body) != a["assessment_digest"]:\n', '        if False:\n'),
 ("S5 commit time self-reported", "sl_pt_001i/longitudinal.py", 'spec["assessor"], time.time_ns(),', 'spec["assessor"], int(spec.get("committed_ns", time.time_ns())),'),
 ("S3 rejected members not followed", "sl_pt_001i/preflight.py", 'syms = sorted(m["symbol"] for m in pop["members"] if m["reference_close"] is not None)', 'syms = sorted(m["symbol"] for m in pop["members"] if m["status"] == "RANKED")'),
 ("P2 absence auto-releases", "sl_pt_001i/lifecycle.py", '        return "ABSENCE_EVIDENCED"\n', '        self.ambiguous.pop(coid); self.ledger.release(coid, "x"); return "NOT_FOUND"\n'),
 ("P2 fill verification skipped", "sl_pt_001i/lifecycle.py", '(fills is None or seen < venue) and', 'False and'),
 ("P2 restart closes FOUND", "sl_pt_001i/lifecycle.py", '(r["type"] == "AMBIGUOUS_RESOLVED" and str(r["body"].get("finding", "")).startswith("NOT_FOUND"))', '(r["type"] == "AMBIGUOUS_RESOLVED")'),
 ("P2 non-marketable limits", "sl_pt_001i/lifecycle.py", 'return ceil_to(quote.ask, inc) if side == "BUY" else floor_to(quote.bid, inc)', 'return floor_to(quote.ask, inc) if side == "BUY" else ceil_to(quote.bid, inc)'),
 ("P2 order transport can cancel", "sl_pt_001i/order_transport.py", 'ORDER_METHODS = frozenset({"GET", "POST"})', 'ORDER_METHODS = frozenset({"GET", "POST", "DELETE"})'),
 ("P2 fills misattributed", "sl_pt_001i/order_transport.py", '"client_order_id": self.order_ids.get(a.get("order_id")),', '"client_order_id": next(iter(self.order_ids.values()), None),'),
 ("P2 Q1-Q5 not enforced", "sl_pt_001i/live_market.py", 'if qr["V1_quote"] != "PASS" or any(v != "PASS" for v in q.values()):', 'if False:'),
 ("P2 V2 not enforced", "sl_pt_001i/live_market.py", 'if out["V1"] != "PASS" or out["V2"] != "PASS":', 'if out["V1"] != "PASS":'),
 ("P2 broker read failure swallowed", "sl_pt_001i/lifecycle.py", '        except BrokerReadError as e:\n            return [f"broker read failed: {e}"]', '        except BrokerReadError as e:\n            return []'),
 ("P2 policy digest not required", "sl_pt_001i/mode_a.py", '    if not typed_digest or typed_digest != pp.get("digest"):', '    if False:'),
 ("P2 instrument identity on by-COID", "sl_pt_001i/order_transport.py", ' or r.get("symbol") not in BTC_SYMBOLS:', ':'),
 ("I4-G01 disposition releases", "sl_pt_001i/lifecycle.py", '        return "HELD"\n', '        self.ambiguous.pop(coid); self.ledger.release(coid, "x"); return "HELD"\n'),
 ("I4-G02 orphan orders ignored", "sl_pt_001i/lifecycle.py", '            if orphans:\n', '            if False:\n'),
 ("I4-G02 account binding ignored", "sl_pt_001i/lifecycle.py", 'if bound and bound[0] != tag:', 'if False:'),
 ("I4-G02 journal per invocation", "sl_pt_001i/mode_a.py", 'd = os.path.join(real, f"sl_pt_001i_state_{tag}")', 'd = os.path.join(real, f"sl_pt_001i_state_{tag}_{id(broker)}")'),
 ("I4-G02 recovery without positive report", "sl_pt_001i/lifecycle.py", 'if isinstance(o, dict) and o.get("_http") == 200 and o.get("status") in TERMINAL:', 'if isinstance(o, dict) and o.get("_http") in (200, 404) and o.get("status", "canceled") in TERMINAL:'),
 ("I4-G03 dust permits entry", "sl_pt_001i/ledger.py", 'return self.position_state(min_order_size, qty_increment) == "FLAT"', 'return self.position_state(min_order_size, qty_increment) in ("FLAT", "DUST")'),
 ("I4-G03 dust reported as completed", "sl_pt_001i/operational.py", 'elif filled["EXIT"] > 0 and end == "FLAT" and not engine.ambiguous:', 'elif filled["EXIT"] > 0 and end in ("FLAT", "DUST") and not engine.ambiguous:'),
 ("I5 economics single fee leg", "sl_pt_001i/economics.py", 'return ratio * (1 + T / N) / (1 - fee) ** 2 - 1', 'return ratio * (1 + T / N) / (1 - fee) - 1'),
 ("S9 no single-invocation lock", "sl_pt_001i/mode_a.py", '        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)', '        fd = os.open(path, os.O_CREAT | os.O_WRONLY)'),
 ("S9 drift not recorded", "sl_pt_001i/lifecycle.py", '            if dc or db:\n', '            if False:\n'),
 ("F1 scan cutoff at acquisition start", "sl_pt_001i/preflight.py", '    cutoff_ns = clock() if clock else now_ns', '    cutoff_ns = now_ns'),
 ("F1 skew never flagged", "sl_pt_001i/preflight.py", '"CLOCK_SKEW_SUSPECTED" if lo < -1.0 or hi > 3.0 else "OK"', '"OK"'),
 ("I6 session does not stop when valid", "sl_pt_001i/preflight.py", '        if res in VALID:\n            break\n', '        if res in VALID:\n            pass\n'),
 ("I6 Retry-After ignored", "sl_pt_001i/transport.py", 'wait, why = float(int(ra)), f"{r.cls}: Retry-After {ra}"', 'wait, why = 0.0, f"{r.cls}: Retry-After {ra}"'),
 ("I6 waits unbounded by deadline", "sl_pt_001i/transport.py", '(rem is None or wait_s + self.min_request_s <= rem)', 'True'),
 ("I6 older BTC refresh used", "sl_pt_001i/preflight.py", '("BTC/USD" not in quotes or qb["t_ns"] >= quotes["BTC/USD"]["t_ns"])', 'True'),
 ("I6/I7 boundary (forming / inclusive-end) bar kept", "sl_pt_001i/preflight.py", 'keep = [b for b in bs if b["t_ns"] + 60 * NS <= end]', 'keep = list(bs)'),
 ("I6 future quotes not attributed", "sl_pt_001i/preflight.py", 'if qa.get("future") or (rep.get("clock_skew") or {}).get("status") == "CLOCK_SKEW_SUSPECTED":', 'if False:'),
 ("A scan uses incomplete batch", "sl_pt_001i/preflight.py", 'usable = pag == "COMPLETE" and st in', 'usable = st in'),
 ("I6-G01 truncated wait then early retry", "sl_pt_001i/transport.py", '            if not self._fits(wait):                                # I6-G01', '            if False:'),
 ("I6-G01 max_wait not enforced", "sl_pt_001i/transport.py", 'return wait_s <= self.max_wait_s and (', 'return ('),
 ("I6-G01 reserve reset bypassed", "sl_pt_001i/transport.py", '            if not self._fits(need):\n', '            if False:\n'),
 ("I6-G02 no pre-request deadline check", "sl_pt_001i/transport.py", 'if rem is not None and rem < self.min_request_s:', 'if False:'),
 ("I6-G02 socket timeout unbounded", "sl_pt_001i/transport.py", 'self.inner.timeout = max(0.5, min(self.base_timeout, rem))', 'pass'),
 ("I7 held request blamed on Alpaca", "sl_pt_001i/preflight.py", '    if held:  ', '    if False:  '),
 ("I7 missed slot caught up", "sl_pt_001i/observe.py", '            if lag > late_s:\n', '            if False:\n'),
 ("I7 no per-slot deadline", "sl_pt_001i/observe.py", 'pt.deadline_ns = min(sched + allowance_s * NS, hard_end)', 'pt.deadline_ns = None'),
 ("I7 change attributed across a gap", "sl_pt_001i/observe.py", 'have_prev = bool(prev and prev["slot"] == k - 1 and prev["status"] == "COMPLETED")', 'have_prev = bool(prev)'),
 ("I7 snapshot error ends session", "sl_pt_001i/observe.py", 'except Exception as e:                                   # one bad', 'except ZeroDivisionError as e:                                   # one bad'),
 ("I7 persistence bridges unobserved slot", "sl_pt_001i/observe.py", 'if not obs or s not in ranked:', 'if obs and s not in ranked:'),
 ("I7 censored run given an upper bound", "sl_pt_001i/observe.py", '= None if (r["censored_start"] or r["censored_end"]) else', '= None if False else'),
 ("I7 rank change on unrankable snapshot", "sl_pt_001i/observe.py", 'if both_rankable and a["ranked"] != b["ranked"]:', 'if a["ranked"] != b["ranked"]:'),
]
out = [f"# Strike I-3 .. I-7 mutation check: each defect injected into a scratch copy; the I-3 suite must FAIL",
       f"# Python {sys.version.split()[0]}, {datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}"]
bad = 0
for name, f, a, b in M:
    d = tempfile.mkdtemp(); h = os.path.join(d, "harness")
    shutil.copytree(SRC, h, ignore=shutil.ignore_patterns("__pycache__", "results", "*.pyc"))
    p = os.path.join(h, f); s = open(p).read()
    if s.count(a) != 1:
        out.append(f"BADPATCH  {name}  (pattern count {s.count(a)})"); bad += 1; continue
    open(p, "w").write(s.replace(a, b))
    r = subprocess.run([sys.executable, "-B", "-m", "unittest", "-q"], cwd=os.path.join(h, "tests_i"),
                       capture_output=True, text=True, timeout=300, stdin=subprocess.DEVNULL)
    last = [l for l in r.stderr.strip().split("\n") if l.startswith(("OK", "FAILED"))][-1:]
    det = r.returncode != 0
    bad += not det
    out.append(f"{'DETECTED' if det else 'MISSED  '}  {name:<38} {last[0] if last else r.returncode}")
    shutil.rmtree(d)
print("\n".join(out), flush=True); sys.exit(1 if bad else 0)
