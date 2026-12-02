"""Strike I-3 .. I-8 mutation check on a scratch copy of harness/, against a mandatory clean control."""
import os, re, shutil, subprocess, sys, tempfile, datetime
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
 ("I4-G02/EAR-0022 continuity ignored", "sl_pt_001i/lifecycle.py", "are absent from this account's order history (EAR-0022)\"] if lost else [])", "are absent from this account's order history (EAR-0022)\"] if False else [])"),
 ("I4-G02 journal per invocation", "sl_pt_001i/mode_a.py", 'd = os.path.join(real, f"sl_pt_001i_state_{source}")', 'd = os.path.join(real, f"sl_pt_001i_state_{source}_{id(object())}")'),
 ("I4-G02 recovery without positive report", "sl_pt_001i/lifecycle.py", 'if isinstance(o, dict) and o.get("_http") == 200 and o.get("status") in TERMINAL:', 'if isinstance(o, dict) and o.get("_http") in (200, 404) and o.get("status", "canceled") in TERMINAL:'),
 ("I4-G03 dust permits entry", "sl_pt_001i/ledger.py", 'return self.position_state(min_order_size, qty_increment) == "FLAT"', 'return self.position_state(min_order_size, qty_increment) in ("FLAT", "DUST")'),
 ("I4-G03 dust reported as completed", "sl_pt_001i/operational.py", 'elif filled["EXIT"] > 0 and end == "FLAT" and not engine.ambiguous:', 'elif filled["EXIT"] > 0 and end in ("FLAT", "DUST") and not engine.ambiguous:'),
 ("I5 economics single fee leg", "sl_pt_001i/economics.py", 'return ratio * (1 + T / N) / (1 - fee) ** 2 - 1', 'return ratio * (1 + T / N) / (1 - fee) - 1'),
 ("S9 no single-invocation lock", "sl_pt_001i/mode_a.py", '        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)', '        fd = os.open(path, os.O_CREAT | os.O_WRONLY)'),
 ("S9 drift not recorded", "sl_pt_001i/lifecycle.py", '            if dc or db:\n', '            if False:\n'),
 ("F1 scan cutoff at acquisition start", "sl_pt_001i/preflight.py", '    cutoff_ns = clock() if clock else now_ns', '    cutoff_ns = now_ns'),
 ("F1 skew never flagged", "sl_pt_001i/preflight.py", '"CLOCK_SKEW_SUSPECTED" if lo < -1.0 or hi > 3.0 else "OK"', '"OK"'),
 ("I6 session does not stop when valid", "sl_pt_001i/preflight.py", '        if res in VALID:\n            break\n', '        if res in VALID:\n            pass\n'),
 ("I6 Retry-After ignored", "sl_pt_001i/transport.py", 'wait, why = ra, f"{r.cls}: Retry-After', 'wait, why = 0.0, f"{r.cls}: Retry-After'),
 ("I6 waits unbounded by deadline", "sl_pt_001i/transport.py", '(rem is None or wait_s + self.min_request_s <= rem)', 'True'),
 ("I6 older BTC refresh used", "sl_pt_001i/preflight.py", '("BTC/USD" not in quotes or qb["t_ns"] >= quotes["BTC/USD"]["t_ns"])', 'True'),
 ("I6/I7 boundary (forming / inclusive-end) bar kept", "sl_pt_001i/preflight.py", 'keep = [b for b in bs if b["t_ns"] != end]', 'keep = list(bs)'),
 ("I6 future quotes not attributed", "sl_pt_001i/preflight.py", 'if qa.get("future") or (rep.get("clock_skew") or {}).get("status") == "CLOCK_SKEW_SUSPECTED":', 'if False:'),
 ("A scan uses incomplete batch", "sl_pt_001i/preflight.py", 'usable = pag == "COMPLETE" and st in', 'usable = st in'),
 ("I6-G01 truncated wait then early retry", "sl_pt_001i/transport.py", '            if not self._fits(wait):                                # I6-G01: never truncate, never retry early', '            if False:'),
 ("I6-G01 max_wait not enforced", "sl_pt_001i/transport.py", 'return wait_s <= self.max_wait_s and (', 'return ('),
 ("I6-G01 reserve/cooldown wait truncated", "sl_pt_001i/transport.py", '            if not self._fits(need):\n', '            if False:\n'),
 ("I6-G02 no pre-request deadline check", "sl_pt_001i/transport.py", 'if rem is not None and rem < self.min_request_s:', 'if False:'),
 ("I6-G02 socket timeout unbounded", "sl_pt_001i/transport.py", 'self.inner.timeout = max(0.5, min(self.base_timeout, rem))', 'pass'),
 ("I7 held request blamed on Alpaca", "sl_pt_001i/preflight.py", '    if held:  ', '    if False:  '),
 ("I7-G01 boundary set-aside swallows t > end", "sl_pt_001i/preflight.py", 'keep = [b for b in bs if b["t_ns"] != end]', 'keep = [b for b in bs if b["t_ns"] < end]'),
 ("I7 missed slot caught up", "sl_pt_001i/observe.py", '            if lag > late_s:\n', '            if False:\n'),
 ("I7 no per-slot deadline", "sl_pt_001i/observe.py", 'pt.deadline_ns = admissible', 'pt.deadline_ns = None'),
 ("I7 change attributed across a gap", "sl_pt_001i/observe.py", 'prev = snaps[-1] if snaps and snaps[-1]["slot"] == k - 1 and snaps[-1]["status"] == "COMPLETED" else None', 'prev = snaps[-1] if snaps else None'),
 ("I7 snapshot error ends session", "sl_pt_001i/observe.py", 'except Exception as e:                                   # one bad', 'except ZeroDivisionError as e:                                   # one bad'),
 ("I7 persistence bridges unobserved slot", "sl_pt_001i/observe.py", 'if not obs or broken or s not in ranked:', 'if obs and not broken and s not in ranked:'),
 ("I7-G05 gap-terminated run not censored", "sl_pt_001i/observe.py", '                r["censored_end"] = not seen                              # I8-G07: unobserved -> censored', '                r["censored_end"] = False'),
 ("I7 rank change on unrankable snapshot", "sl_pt_001i/observe.py", 'if both_rankable and a["ranked"] != b["ranked"]:', 'if a["ranked"] != b["ranked"]:'),
 ("I7-G02 cooldown not honoured", "sl_pt_001i/transport.py", 'held = self._honour_cooldown(url)', 'held = None'),
 ("I7-G02 cooldown dropped on give-up", "sl_pt_001i/transport.py", '            self._set_cooldown(wait, why)', '            pass'),
 ("I7-G03 overdue observation accepted", "sl_pt_001i/observe.py", 'overdue = cut is not None and int(cut) > admissible_until', 'overdue = False'),
 ("I7-G04 deadline anchored to late start", "sl_pt_001i/observe.py", 'admissible = min(sched + allowance_s * NS, hard_end)', 'admissible = min(now + allowance_s * NS, hard_end)'),
 ("I7-G04 absolute monotonic limit ignored", "sl_pt_001i/observe.py", 'mono_limit = m0 + (duration_s + allowance_s + interval_s) * NS', 'mono_limit = m0 + 10 ** 18'),
 ("I7-G04 clock discontinuity not recorded", "sl_pt_001i/observe.py", 'disc = round(sk - last_skew, 3) if abs(sk - last_skew) > discontinuity_s else None', 'disc = None'),
 ("I7-G05 continuous persistence claimed", "sl_pt_001i/observe.py", 'r["continuous_persistence"] = "UNVERIFIED"', 'r["continuous_persistence"] = "VERIFIED"'),
 ("I7-G06 contributing failures dropped", "sl_pt_001i/observe.py", '"contributing_failures": contributing(rep, events),', '"contributing_failures": {},'),
 ("I7-G07 reference from display metrics", "sl_pt_001i/opportunity.py", 'ref = m.get("reference_close")', 'ref = (m.get("metrics") or {}).get("close")'),
 ("I7-G07 legacy precision guard off", "sl_pt_001i/opportunity.py", 'if prov == "LEGACY_6DP" and legacy_reference_error(', 'if False and legacy_reference_error('),
 ("I7-G08 file never committed", "sl_pt_001i/preflight.py", '    os.replace(tmp, path)\n', '    pass\n'),
 ("I7 early failure hides held request", "sl_pt_001i/preflight.py", '"response_classes": _class_counts(t.responses[r0:]), "responses": list(t.responses[r0:])}, None', '"responses": list(t.responses[r0:])}, None'),
 ("I8-G01 unrankable treated as evaluated", "sl_pt_001i/observe.py", '    if valid and not evaluated:\n', '    if False:\n'),
 ("I8-G01 unevaluated gates shown as zero", "sl_pt_001i/observe.py", 'if evaluated else None)                     # I8-G01', 'if True else None)                     # I8-G01'),
 ("I8-G02 transition from unevaluated state", "sl_pt_001i/observe.py", 'evaluated = lambda x: x in ("ELIGIBLE", "EXCLUDED")', 'evaluated = lambda x: x is not None'),
 ("I8-G07 unobserved reported as lost", "sl_pt_001i/observe.py", 'if a["ranked"] and b["data"] != "VALID":', 'if False:'),
 ("I8-G05 change across a discontinuity", "sl_pt_001i/observe.py", 'prev if sn["status"] == "COMPLETED" and not disc else None', 'prev if sn["status"] == "COMPLETED" else None'),
 ("I8-G05 deadline on wall time", "sl_pt_001i/transport.py", 'else (self._deadline_mono - self.mono()) / 1e9', 'else (self._deadline_wall - self.clock()) / 1e9'),
 ("I8-G05 cooldown on wall time", "sl_pt_001i/transport.py", 'need = (self._cooldown_mono - self.mono()) / 1e9', 'need = (self._cooldown_mono - self.mono() - (self.clock() - self.mono())) / 1e9'),
 ("I8-G06 HTTP-date Retry-After ignored", "sl_pt_001i/transport.py", 'return max(0.0, dt.timestamp() - self.clock() / 1e9) if dt.tzinfo is not None else None', 'return None'),
 ("I8-G08 fresh reference labelled legacy", "sl_pt_001i/longitudinal.py", '            m["reference_provenance"] = "DEADLINE_BAR_CLOSE"', '            pass'),
 ("I8-G08 zero reference not rejected", "sl_pt_001i/opportunity.py", 'if not m["reference_close"] > 0:', 'if False:'),
 ("I8-G09 partial BTC bars pass", "sl_pt_001i/preflight.py", 'chk("BTC/USD 1-min bars complete and valid", comp["status"] == "COMPLETE",', 'chk("BTC/USD 1-min bars complete and valid", True,'),
 ("I8-G09 readiness evidence not required", "sl_pt_001i/preflight.py", 'chk("execution-readiness evidence present", not missing,', 'chk("execution-readiness evidence present", True,'),
 ("I8-G10 slot counted committed before writing", "sl_pt_001i/preflight.py", '        _append_artifacts(d, files, sums)\n        committed.append(k)', '        committed.append(k)\n        _append_artifacts(d, files, sums)'),
 ("I8-G10 partial file left on interrupt", "sl_pt_001i/preflight.py", '        if os.path.exists(tmp):\n            os.remove(tmp)', '        pass'),
 ("I8-G03 concentration from wrong return", "sl_pt_001i/radar.py", '"max_single_share": round(d2[j] / tot, 4)', '"max_single_share": round(d2[order[-1]] / tot, 4)'),
 ("I8 outcome provenance summary mixed up", "sl_pt_001i/preflight.py", '"from_deadline": outcome_status_summary(crec)', '"from_deadline": outcome_status_summary(orec)'),
 ("I8R decomposes without reproducing", "sl_pt_001i/preflight.py", '    if not reproduced:                                       # the retrieval', '    if False:                                       # the retrieval'),
 ("I8R window filter removed", "sl_pt_001i/preflight.py", 'if start <= b["t_ns"] < end}', 'if True}'),
 ("I8R leave-one-out keeps the largest", "sl_pt_001i/preflight.py", 'loo = [x for k, x in enumerate(lr) if k != j]', 'loo = list(lr)'),
 ("I8R retrospective labelled original", "sl_pt_001i/preflight.py", '"provenance": "RETROSPECTIVE_RETRIEVAL",', '"provenance": "ORIGINAL",'),
 ("I9-G01 headers dropped on body failure", "sl_pt_001i/transport.py", 'return Response(url, "INCOMPLETE_RESPONSE", status=r.status, error=type(e).__name__, headers=kept)', 'return Response(url, "INCOMPLETE_RESPONSE", status=r.status, error=type(e).__name__, headers={})'),
 ("I9-G02 no post-acquisition skew check", "sl_pt_001i/observe.py", 'if abs(sk_after - sk) > discontinuity_s and sn["status"] == "COMPLETED":', 'if False:'),
 ("I9-G02 run_session deadline on wall", "sl_pt_001i/preflight.py", '    mono = mono or clock                                     # I9-G02', '    mono = clock                                     # I9-G02'),
 ("I9-G03 quote freshness not required", "sl_pt_001i/preflight.py", '        missing.append("fresh_quote")', '        pass'),
 ("I9-G04 re-observation counted as emergence", "sl_pt_001i/observe.py", 'elif b["ranked"] and a["data"] != "VALID":', 'elif False:'),
 ("I9-G05 invalid retrieval decomposed", "sl_pt_001i/preflight.py", 'if comp["status"] == "INVALID" or res["conflicts"] or res["invalid"]:', 'if False:'),
 ("I9-G05 terminal bar unchecked", "sl_pt_001i/preflight.py", 'if rec_last is not None and int(rec_last) != bars[-1][0]:', 'if False:'),
 ("I9-G03 stale quote passes", "sl_pt_001i/preflight.py", 'age is not None and -2 <= age <= RD.LIMITS["max_quote_age_s"], {"age_s": age})   # I9-G03', 'True, {"age_s": age})   # I9-G03'),
 ("EAR-0021 F02 transfer guard removed", "sl_pt_001i/lifecycle.py", '        if a.proposal_id != p.proposal_id:\n            self._kill(a, p, ["authorization bound to a different proposal"])\n', ''),
 ("EAR-0021 F02 digest not shown", "sl_pt_001i/terminal.py", 'out.append(_line(f"[POLICY]   digest {pol.digest()}"))', 'pass'),
 ("EAR-0021 F02 R8 cap not shown", "sl_pt_001i/terminal.py", ' (R8 cap ${S(pol.max_btc_notional)})', ''),
 ("EAR-0021 F05 account body hash kept", "sl_pt_001i/preflight.py", 't.responses[-1]["sha256"] = "OMITTED (account body carries identifiers)"', 'pass'),
 ("EAR-0022 venue id not compared", "sl_pt_001i/lifecycle.py", "(v is not None and seen[c] != v)", "False"),
 ("EAR-0022 recovered order not an anchor", "sl_pt_001i/lifecycle.py", 'anchors.setdefault(r["body"]["coid"], r["body"].get("venue_id") or None)', 'pass'),
 ("EAR-0022 legacy tag journal accepted", "sl_pt_001i/lifecycle.py", 'if self.journal.of_type("ACCOUNT_BOUND"):', 'if False:'),
 ("EAR-0022 offline shares paper state", "sl_pt_001i/mode_a.py", 'f"sl_pt_001i_state_{source}"', 'f"sl_pt_001i_state_paper"'),
 ("EAR-0022 any source accepted", "sl_pt_001i/mode_a.py", "    if source not in STATE_SOURCES:\n        raise ValueError(source)\n", ""),
 ("EAR-0022 signal statement altered", "sl_pt_001i/terminal.py", '"SIGNAL: NONE \\u2014 OPERATIONAL TEST"', '"SIGNAL: NONE - OPERATIONAL TEST"'),
 ("EAR-0022 account id hash persisted", "sl_pt_001i/lifecycle.py", '"anchors_verified": len(anchors)})', '"anchors_verified": len(anchors), "tag": hashlib.sha256(str(acct.get("id", "")).encode()).hexdigest()[:16]})'),
 ("EAR-0024 CX-01 socketless gate skipped", "sl_pt_001i/order_transport.py", '                    if why:\n                        raise TransportNotSent("send gate: "', '                    if False:\n                        raise TransportNotSent("send gate: "'),
 ("EAR-0024 CX-01 expiry not checked at send", "sl_pt_001i/lifecycle.py", 'if now3 > a.deadline_ns: g.append("authorization expired at send")', 'pass'),
 ("EAR-0024 CX-01 quote age not checked at send", "sl_pt_001i/lifecycle.py", 'if now3 - quote.t_ns > self.policy.freshness_s * NS: g.append("quote stale at send")', 'pass'),
 ("EAR-0024 CX-01 clock regression ignored", "sl_pt_001i/lifecycle.py", 'if now3 < t_intent: g.append', 'if False: g.append'),
 ("EAR-0024 CX-01 gate not passed by engine", "sl_pt_001i/lifecycle.py", "resp = self.broker.submit_order(body, send_gate=send_gate)", "resp = self.broker.submit_order(body)"),
 ("EAR-0024 CX-02 identity mismatch accepted", "sl_pt_001i/lifecycle.py", '        return ["broker account does not match the operator-attested account (CX-02)"]', '        return []'),
 ("EAR-0024 CX-02 missing identity accepted", "sl_pt_001i/lifecycle.py", '        return ["account identity unavailable from the broker (CX-02)"]', '        return []'),
 ("EAR-0024 CX-02 attestation skipped at build", "sl_pt_001i/mode_a.py", "            f = identity_failures(attested_account, acct)\n            if f:", "            f = []\n            if f:"),
 ("EAR-0024 CX-02 identity not before recovery", "sl_pt_001i/lifecycle.py", "                f += self.identity_failures(self.broker.get_account())", "                self.broker.get_account()"),
 ("EAR-0024 CX-02 identity not at pre-send", "sl_pt_001i/lifecycle.py", "        f += self.identity_failures(acct)                                  # EAR-0024 (CX-02): again at pre-send", "        pass"),
 ("EAR-0024 CX-02 GENESIS balances ignored", "sl_pt_001i/mode_a.py", "if Fraction(str(eng.ledger.cash)) != Fraction(str(cash)) or", "if False and"),
 ("EAR-0024 CX-02 report age not checked", "sl_pt_001i/mode_a.py", "        if age is None or age < -120 or age > MAX_PREFLIGHT_AGE_S:", "        if False:"),
 ("EAR-0024 CX-02 same-invocation FOUND not an anchor", "sl_pt_001i/lifecycle.py", 'if str(r["body"].get("finding", "")).startswith("FOUND"):', 'if r["body"].get("finding") == "FOUND_ON_RECOVERY":'),
 ("EAR-0024 CX-03 invalid history reconciles", "sl_pt_001i/lifecycle.py", "        if not isinstance(rows, list) or not all(isinstance(o, dict) for o in rows):     # EAR-0024 (CX-03)", "        if False:"),
 ("EAR-0024 CX-03 unreconciled reported completed", "sl_pt_001i/operational.py", 'and status["reconciliation_failures"]:', 'and False:'),
 ("EAR-0024 CX-03 entry after failed reconciliation", "sl_pt_001i/lifecycle.py", 'if recs and recs[-1]["body"].get("ok") != "yes": f.append', 'if False: f.append'),
 ("EAR-0024 CX-03 entries permitted unreconciled", "sl_pt_001i/lifecycle.py", '"yes" if (st == "FLAT" and not rec) else "no"', '"yes" if st == "FLAT" else "no"'),
 ("EAR-0024 CX-04 declined approvable", "sl_pt_001i/lifecycle.py", 'if any(r["body"]["proposal_id"] == p.proposal_id for r in self.journal.of_type("DECLINED")):', 'if False:'),
 ("EAR-0024 CX-04 prior-invocation proposal approvable", "sl_pt_001i/lifecycle.py", 'if r["seq"] >= self.invocation_start}', 'if True}'),
 ("EAR-0024 CX-04 unused approval survives restart", "sl_pt_001i/lifecycle.py", '            self.auth_state[aid] = "KILLED"', '            continue'),
 ("EAR-0024 CX-05 release after failed fill reads", "sl_pt_001i/lifecycle.py", "            if fills is None and self.settle_tries.get(coid, 0) + 1 >= self.policy.fill_verify_attempts:", "            if False:"),
 ("EAR-0024 CX-05 recovery without fill evidence", "sl_pt_001i/lifecycle.py", 'if fl is None or bad or got != Fraction(o.get("filled_qty") or "0"):', "if False:"),
 ("EAR-0024 CX-05 off-grid minimum not sized", "sl_pt_001i/lifecycle.py", "    while floor_to(q * keep, inc) < mn:\n        q += inc\n", ""),
 ("EAR-0025 CX-01 first-byte gate ignores refusal", "sl_pt_001i/order_transport.py", "            if why:\n                raise SendGateRefused", "            if False:\n                raise SendGateRefused"),
 ("EAR-0025 CX-01 socket not wrapped", "sl_pt_001i/order_transport.py", "gated = conn.sock = _GatedSocket(conn.sock, send_gate)", "gated = None"),
 ("EAR-0025 CX-01 pre-first-byte failure called uncertain", "sl_pt_001i/order_transport.py", "if gated is not None and not gated.bytes_attempted:", "if False:"),
 ("EAR-0025 CX-02 missing D11 receipt accepted", "sl_pt_001i/binding.py", "    if rc is None:\n        f.append", "    if False:\n        f.append"),
 ("EAR-0025 CX-02 D11 receipt of another account accepted", "sl_pt_001i/binding.py", "    elif not hmac.compare_digest(rc, c):", "    elif False:"),
 ("EAR-0025 CX-02 registered commitment not compared", "sl_pt_001i/binding.py", '        if not hmac.compare_digest(str(paper.get("commitment", "")), c):', "        if False:"),
 ("EAR-0025 CX-02 second registered root accepted", "sl_pt_001i/binding.py", '        if _norm(paper.get("root", "")) != _norm(state_root):', "        if False:"),
 ("EAR-0025 CX-02 retired root accepted", "sl_pt_001i/binding.py", '    if any(_norm(r) == _norm(state_root) for r in reg["retired_roots"]):', "    if False:"),
 ("EAR-0025 CX-02 domain authority lock skipped", "sl_pt_001i/mode_a.py", "                authority = BD.acquire_authority(home)", "                authority = None"),
 ("EAR-0025 CX-02 engine ignores the binding verifier", "sl_pt_001i/lifecycle.py", "        return f + (self.account_verifier(acct) if self.account_verifier is not None else [])", "        return f"),
 ("EAR-0025 CX-02 re-registration accepted", "sl_pt_001i/mode_a.py", "    if register_root:\n        raise", "    if False:\n        raise"),
 ("EAR-0025 CX-02 handover with unresolved state", "sl_pt_001i/binding.py", "        if u:\n            raise BindingRefused", "        if False:\n            raise BindingRefused"),
 ("EAR-0025 CX-02 handover without confirmation", "sl_pt_001i/binding.py", '    if confirm != "HANDOVER":', "    if False:"),
 ("EAR-0025 CX-02 malformed registry accepted", "sl_pt_001i/binding.py", '    if not isinstance(r, dict) or r.get("version") != VERSION', '    if False and r.get("version") != VERSION'),
 ("EAR-0025 CX-03 coverage not checked", "sl_pt_001i/lifecycle.py", "        f += self._coverage_failures(rows, intents)", "        pass"),
 ("EAR-0025 CX-03 missing accepted order ignored", "sl_pt_001i/lifecycle.py", "            if not got:\n                f.append", "            if False:\n                f.append"),
 ("EAR-0025 CX-03 duplicate rows ignored", "sl_pt_001i/lifecycle.py", "            if len({str(o.get(\"id\")) for o in got}) > 1 or len(got) > 1:", "            if False:"),
 ("EAR-0025 CX-03 terms not compared", "sl_pt_001i/lifecycle.py", "            if not same:", "            if False:"),
 ("EAR-0025 CX-05 conflicting fill ids accepted", "sl_pt_001i/lifecycle.py", "            if seen[fid] != key:", "            if False:"),
 ("EAR-0025 CX-05 recovery sums raw rows", "sl_pt_001i/lifecycle.py", 'uniq, bad, _ = unique_fills(fl, c, side) if fl is not None else ([], ["fills unreadable"], [])', 'uniq, bad = [x for x in fl or [] if x.get("client_order_id") == c], ([] if fl is not None else ["unreadable"])'),
 ("EAR-0025 CX-05 invalid fills settle", "sl_pt_001i/lifecycle.py", "            if bad:                                                     # EAR-0025 (CX-05)", "            if False:                                                   # EAR-0025 (CX-05)"),
 ("EAR-0025 FD-1 R20 option A restored", "sl_pt_001i/lifecycle.py", "daily_loss_stop=min(Fraction(15), eq * Fraction(3, 100))", "daily_loss_stop=eq * Fraction(3, 100)"),
]
FILTER = sys.argv[2] if len(sys.argv) > 2 else ""          # EAR-0025: optional name prefix for targeted runs
M = [m for m in M if m[0].startswith(FILTER)]
CMD = [sys.executable, "-B", "-m", "unittest", "-v"]
FAIL_LINE = re.compile(r"^(ERROR|FAIL): (\S+) \(([^)]+)\)", re.M)


def scratch():
    d = tempfile.mkdtemp(); h = os.path.join(d, "harness")
    shutil.copytree(SRC, h, ignore=shutil.ignore_patterns("__pycache__", "results", "*.pyc"))
    return d, h


def run_suite(h):
    """The SAME command and environment for the control and every mutation (I8-G11)."""
    r = subprocess.run(CMD, cwd=os.path.join(h, "tests_i"), capture_output=True, text=True, timeout=600,
                       stdin=subprocess.DEVNULL)
    failing = sorted({f"{m.group(3)}" for m in FAIL_LINE.finditer(r.stderr)})
    ran = re.search(r"^Ran (\d+) tests?", r.stderr, re.M)
    last = [l for l in r.stderr.strip().split("\n") if l.startswith(("OK", "FAILED"))][-1:]
    return r.returncode, failing, int(ran.group(1)) if ran else 0, (last[0] if last else str(r.returncode))


out = [f"# Strike I-3 .. EAR-0025 mutation check: each defect injected into a scratch copy; DETECTED only if the clean",
       f"# control passes and at least one named test fails that passed in the control (I8-G11)",
       f"# Python {sys.version.split()[0]}, {datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}",
       f"# command: python -B -m unittest -v (cwd = scratch harness/tests_i, stdin = DEVNULL)"]
d, h = scratch()
rc, base_fail, base_ran, base_last = run_suite(h)
shutil.rmtree(d)
out.append(f"CONTROL   unmodified scratch copy: {base_last}; ran {base_ran}; failing {len(base_fail)}")
if rc != 0 or base_fail or base_ran == 0:
    out += [f"  control failure: {t}" for t in base_fail]
    out.append("ABORTED: the unmodified scratch copy does not pass; no mutation result would be meaningful")
    print("\n".join(out), flush=True); sys.exit(2)
bad = 0
for name, f, a_, b_ in M:
    d, h = scratch()
    p = os.path.join(h, f); src = open(p).read()
    if src.count(a_) != 1:
        out.append(f"BADPATCH  {name}  (pattern count {src.count(a_)})"); bad += 1; shutil.rmtree(d); continue
    open(p, "w").write(src.replace(a_, b_))
    try:
        compile(open(p).read(), p, "exec")                  # a mutant that does not compile proves nothing
    except SyntaxError as e:
        out.append(f"INVALID_MUTANT  {name}  (does not compile: {e.msg}, line {e.lineno})"); bad += 1
        shutil.rmtree(d); continue
    rc, failing, ran, last = run_suite(h)
    newly = [t for t in failing if t not in base_fail and "_FailedTest" not in t]   # import failure is not detection
    det = rc != 0 and bool(newly)
    bad += not det
    shown = ", ".join(t.rsplit(".", 2)[-2] + "." + t.rsplit(".", 1)[-1] for t in newly[:3]) + (f" (+{len(newly) - 3})" if len(newly) > 3 else "")
    out.append(f"{'DETECTED' if det else 'MISSED  '}  {name:<44} {last}  by: {shown or '-'}")
    shutil.rmtree(d)
out.append(f"SUMMARY   {len(M) - bad}/{len(M)} detected against a clean control of {base_ran} tests")
print("\n".join(out), flush=True); sys.exit(1 if bad else 0)
