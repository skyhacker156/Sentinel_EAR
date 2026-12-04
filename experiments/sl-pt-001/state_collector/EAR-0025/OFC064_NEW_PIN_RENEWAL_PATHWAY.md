# OFC-064 — Minimum compliant renewal if a new implementation pin is adopted (Claude)

**TEMPORAL DECOUPLING — READY FOR FOUNDER ENGINEERING DECISION** (Claude's operational part). Codex's implementation proposal and test matrix, Gemini's 120–180 s assessment and GPT's reconciliation are separate returns. No implementation, broker contact or release.

## 1. Source facts that decide what carries forward (pinned `feed272`)

- **The digest covers only `Policy` dataclass fields** (`Policy.digest()` hashes `self.__dict__`). A hold-alignment change confined to `sl_pt_001i/operational.py`, with **no new `Policy` field**, leaves digest `6e7a62045e18…da6b` unchanged.
- **The EXIT acquires fresh data after the hold.** In `run_mode_a` the EXIT loop calls `propose_exit(…, market.quote(), market.bar_t(), clk(), …)` after `market.sleep(hold_s)`. An alignment wait inserted immediately after the hold sleep therefore precedes the quote and bar acquisition. That answers OFC-064 question 3 for the proposed placement; Codex should confirm.
- **Trap for Codex:** an EXIT data-invalid retry does `market.sleep(30)`, which would land the retry at about :35 and undo the alignment. In first-contact mode the retry must re-align as well, or be bounded by the same rule.
- **Bounded wait:** the extra wait is (65 − (now mod 60)) mod 60, which lies in [0, 60). It is computed once per EXIT proposal and never loops waiting on the market. Total hold is at most 180 s.

**Design steer for Codex (to maximise carry-forward):** keep the change in `operational.py` (first-contact path) and its tests. **Do not touch** `lifecycle.py` (Policy, sizing, `_rule_failures`, `execute`), `preflight.py`, `mode_a.py`, `terminal.py`, `live_market.py`, `binding.py` or `ofc018_run03_evidence.py`. Every carry-forward claim below depends on that file scope, proven by the exact diff.

## 2. Carry-forward table (new pin P2 = `feed272` + one operational.py commit)

| Evidence | Carries? | Condition and what replaces it |
| --- | --- | --- |
| 20 bp selection (OFC-045) | **Substance yes** | The parameter is unchanged, but the record names `feed272`. A one-line founder re-affirmation names P2 |
| GPT exact-pin verification (`e1bb341`) | **No** | New pin: GPT re-verifies P2 (archive, tree, full suites, diff review). Prior results stand for the unchanged files |
| Claude non-author reviews (OFC-038, D-1/D-2) | **Yes, for unchanged files** | New review is limited to the P2 diff and its tests |
| Founder Windows 584/584 | **No** | Rerun §3a setup and suites at P2 (offline) |
| D11R report `8824b5cb…` (01:04:33Z) | **Conditional** | (a) The diff must prove `preflight.py`, the Policy derivation in `lifecycle.py` and `ofc018_run03_evidence.py` are byte-identical, **and** (b) every later gate must finish before **23:00 UTC 2026-12-04**, **and** (c) there must be an explicit founder carry-forward decision naming P2. Otherwise: **fresh D11R** on the run's UTC day |
| Stage D reconstruction (`e07c242` / `f0055da`) | **Yes in substance, if the digest is unchanged** | With a fresh D11R: export the new Tier 2 and check mechanically that `policy_fields` and `policy_digest` are **byte-identical** to `e07c242`. The digest depends only on those fields, so the Codex and GPT reconstructions apply unchanged. Only the observed quote and modeled sizing differ, and they are not digest inputs. Any field difference means a full reconstruction (GPT and Codex decide) |
| D2R / D2R-07 | **No** | Run-scoped. New D2R-07′ names P2, the digest, the report and the Stage D references |
| D15R-07 smoke (`015341Z_47ae11`) | **No** | New pin, and it must be the prefix for the verifier. New D15R under P2; it also re-measures StartupSec for free |
| Step F-07 (`270d844a…`) | **No** | Per-attempt. Renew; it re-measures PreDur |
| D13-07 / pre-START-07 drafts | **Text yes** | Re-issue naming P2. Remove the BUY-approval timing rule; keep the launch guard |
| BUY aligned launch (OFC-058 §4c) | **Yes** | Unchanged. The BUY proposal still targets about :15 |
| Closure verifier (`5622777`, `4931e433…`) | **Yes, with evidence** | Rerun its self-test against P2 (`ofc041_run06_closure_verifier_selftest.py <P2>\harness`). The journal record types are unchanged by a hold change. Use `--historical` with the Run 06 folder |
| Run 06 closure | **Yes** | Historical; it stays in the history guard |

## 3. Shortest pathways

**A. Same UTC day (only if the engineering, verification and Windows tests finish early enough to complete everything before 23:00 UTC 2026-12-04, i.e. 18:00 US Eastern):**

1. Founder engineering decision. Codex implements P2 within the file scope above.
2. Claude reviews the diff, and the verifier self-test passes on P2.
3. GPT exact-pin verification of P2.
4. Founder Windows suites on P2.
5. Founder records: re-affirm the 20 bp selection for P2; **D11R carry-forward decision** (conditions a–c); D2R-07′.
6. D15R-07′ under P2 (calibration and prefix).
7. Step F-07′ (PreDur).
8. D13-07′ and pre-START-07′. Run 07. Closure.

**B. Next UTC day (the realistic default):**

Steps 1–4 as in A, then:
5. **Fresh D11R** under P2.
6. **Stage D-lite.** Export the Tier 2, then check mechanically that `policy_fields` and `policy_digest` equal `e07c242`. The prior Codex and GPT reconstructions apply. GPT confirms. If they are not equal, do a full Stage D.
7. D2R-07′.
8. D15R-07′.
9. Step F-07′.
10. D13-07′ and pre-START-07′. Run 07. Closure.

Under B, the next UTC day begins at 19:00 US Eastern Friday (00:00 UTC Saturday). The whole chain must then finish before 18:00 US Eastern Saturday.

## 4. Operator consequences under P2 (expected)

- BUY: proposal at about :15, about 40 s of unhurried inspection (approve by about :55).
- EXIT: proposal at about :05 after a 120–180 s hold, about 50 s of inspection.
- Both use full checklist verification. There is **no timing rule on when to approve the BUY**.
- The launch guard and the 15 s START rule are unchanged.

## 5. Evidence preservation now

Run 07 evidence under `feed272` is preserved as recorded: D2R-07, D15R-07 smoke `015341Z_47ae11`, Step F-07 `270d844a…`, and PreDur and StartupSec of 2 and 2 s. **Do not run `mode_a` under `feed272`.** If P2 is adopted, that evidence becomes historical. If the founder instead accepts the OFC-063 residual for one experiment, it stays usable until 23:00 UTC 2026-12-04. That is not recommended.
