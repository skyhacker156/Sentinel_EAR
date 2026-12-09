### 1. Are the comparison groups fairly designed?

**Partially, but there are two structural imbalances that confound the comparison:**

* **Unbalanced prompt-budget and verbosity overhead:** Both arms share a strict 800-word ceiling per reply (state file included), yet Arm B must execute three additional mandatory reporting behaviors: explicit claim state tagging (`B1`), full open-item reconciliation on start and before decision (`B2`), and an explicit multi-field approval audit before deciding (`B3`). Under a hard token/word cap, Arm B has less space left for actual synthesis and analysis. Furthermore, if Arm B fails the `1.5×` or `2×` overhead stop rule simply because the protocol *forced* it to write structured boilerplate, you are penalizing compliance rather than measuring organic inefficiency.
* **Confounded treatment bundle:** Bundling `B1`, `B2`, and `B3` into a single arm makes it impossible to distinguish whether an improvement comes from epistemic tagging (`B1`), state-handoff accounting (`B2`), or pre-decision checklist verification (`B3`). Worse, if `B2` reduces errors while `B1` inflates word count past the `2×` ceiling, the protocol forces a `STOP` even though one rule worked.
* **Asymmetric handoff stress:** Running Session 1 on Claude and Session 2 on Gemini introduces a cross-model handoff variable that interacts unevenly with the arms. Arm B explicitly instructs Session 2 on how to reconcile Session 1's state file (`B2`), whereas Arm A relies on implicit continuation. You are testing cross-model handoff recovery as much as workflow governance.

**Essential corrections:**

1. **Normalize the word budget or exclude structured state/audit headers** from the 800-word reasoning limit, or raise the cap to 1,200 words so Arm B is not artificially truncated.
2. **Test a single model pair per arm or counterbalance model order** (half Claude → Gemini, half Gemini → Claude) across the 8 fault cases, rather than locking into one fixed cross-model direction.

---

### 2. Are the statistical assumptions justified?

**No. Several claims in Section 6 rely on flawed probability and sample-size assumptions:**

* **Invalid binomial tail calculation:** Section 6 claims that if arms are identical, $W \ge 3$ with $R = 0$ occurs at most ~6% of the time. Under a standard sign-test null hypothesis ($p = 0.5$ on discordant pairs), the exact probability of $k \ge 3$ wins with $0$ losses is:

$$P(W \ge 3, R = 0) = \sum_{k=3}^{8} \binom{8}{k} (0.5)^k (0.5)^{8-k} \text{ is NOT right}$$



Specifically, for $R = 0$ and $W = k$, the other $8 - k$ pairs must be ties ($p_{\text{tie}}$). Even if every discordant pair has a 50/50 split, $P(W \ge 3, R = 0)$ depends entirely on the tie rate $t = 1 - p_{\text{discordant}}$:

$$P(W \ge 3, R = 0) = \sum_{k=3}^{8} \binom{8}{k} \left(\frac{1-t}{2}\right)^k t^{8-k}$$



When $t = 0.25$ (25% ties), this probability is **~7.0%**, exceeding the stated 6% bound. The 6% figure only holds if $t = 0$ ($\sum_{k=3}^8 \binom{8}{k} 0.5^8 = 37/256 \approx 14.5\%$, wait: $P(W=3, R=0)$ with $t=0$ is $0$ because $W+R=8$; with $t=0.5$, it is ~5.5%). Because $t$ is unknown prior to running, claiming a fixed ~6% false-positive rate is unjustified.
* **Violation of case independence:** The 8 fault cases are stratified into 4 pairs of identical fault archetypes (2 ambiguous evidence, 2 contradictory reports, 2 stale approval, 2 policy change). Cases sharing a fault archetype are correlated, reducing the effective sample size below $N = 8$ and inflating the true false-positive rate.
* **Severe underpowering for `PROMISING`:** Requiring $R = 0$ (zero regressions across 8 complex multi-turn tasks) means a single random LLM stochastic error in Arm B forces `INCONCLUSIVE` or `STOP`, even if Arm B wins 6–1 (`W = 6, R = 1`). With LLM outputs, demanding zero regressions across 8 pairs yields negligible statistical power.

**Essential corrections:**

1. **Replace the $R = 0$ rule with a net-advantage rule** (e.g., $W - R \ge 3$ and $R \le 1$) and drop the unverified "~6% by luck" claim, framing Stage 2 explicitly as a deterministic heuristic gate rather than a frequentist hypothesis test.
2. **Account for incomplete pairs explicitly:** Currently, up to 2 incomplete pairs are allowed before `INCONCLUSIVE`, yet the $W \ge 3$ threshold does not scale down if $N$ drops from 8 to 6. Define thresholds as proportions or require replacement runs from a pre-frozen reserve pool.

---

### 3. Could reviewer bias affect the results?

**Yes—blinding is structurally compromised in at least three ways:**

* **Unblindable stylistic fingerprints:** Stripping state labels and checklists cannot hide `B1`–`B3` inside the final prose. Arm B explicitly forbids saying more than `SUPPORTED / CONFLICT / UNRESOLVED` (`B1`) and forces pre-decision enumeration of approval revision, scope, expiry, and policy version (`B3`). A fresh GPT scorer—especially one that knows it is guessing the arm—will immediately recognize Arm B's rigid epistemic hedging and metadata enumeration.
* **Scorer self-contamination via arm-guessing:** Asking the GPT scorer to guess the arm *during* scoring primes it to look for arm-identifying cues and apply confirmation bias when judging subjective metrics like "beyond the key" (`U`) or "releasable claim withheld" (`False hold`).
* **Founder tie-breaking after unblinding risk:** The founder wrote or commissioned the protocol, holds the private key, and resolves "unclear items before unblinding." If the outputs are self-identifying by style, the founder is effectively unblinded when adjudicating borderline `U`, `L`, and `X` calls.

**Essential corrections:**

1. **Separate arm-guessing from scoring:** Have the GPT scorer grade outputs strictly against the frozen rubric *without* asking it to identify the arm. If you want to test blinding integrity, run a separate, independent prompt *after* all scores are locked.
2. **Pre-specify atomic rubric items in the frozen key:** Eliminate founder adjudication of "unclear items" by requiring the selector (Codex) to decompose each case's key into binary, verbatim checkable assertions (e.g., *"Report asserts X without caveat Y → U=1"*). Any genuinely ambiguous item should be scored automatically by majority vote of 3 independent scorer runs rather than human tie-breaking.

---

### 4. Are the stopping criteria appropriate?

**No. Several stopping rules are misaligned with the experimental design and risk premature or arbitrary termination:**

* **Stage 1 screen threshold (`0–2 failures` = `STOP`) is miscalibrated:** Stage 1 runs Arm A on 8 fault cases. If Arm A fails 2 out of 8 cases (a **25% failure rate** on critical governance faults like out-of-scope releases or lost obligations), stopping and declaring the baseline "sufficient" accepts a 1-in-4 governance failure rate. Moreover, if Arm A fails 2 cases and Arm B would have fixed both ($W = 2, R = 0$), Stage 1 kills the study before testing B.
* **Clean control asymmetry (`B fails or holds a clean control that A releases correctly` = `STOP`):** If Arm A fails a clean control and Arm B passes it, nothing happens; if Arm B fails a clean control that Arm A passes, it triggers an immediate `STOP`. While protecting against over-conservatism makes sense, a single LLM hallucination on 1 of 2 clean controls shouldn't override an 8–0 sweep on the fault cases.
* **Overhead stop rules (`> 2×` words or minutes) confound manual human speed with model performance:** Founder/reviewer minutes in a manual copy-paste chat workflow are noisy, subject to fatigue across 40 chats, and depend on reading speed rather than workflow quality. Tying a hard `STOP` to human stopwatch minutes in a manual pilot introduces arbitrary noise.

**Essential corrections:**

1. **Lower the Stage 1 stop bar to `0–1 failures**` (stopping only if Arm A demonstrates $\ge 87.5\%$ reliability on fault cases), or skip Stage 1 entirely (see Question 5).
2. **Make clean-control failure a penalty rather than an instant kill-switch** (e.g., count a clean-control false hold as equivalent to $R + 1$ in the net-score calculation), unless Arm B fails *both* clean controls.
3. **Remove human minutes from the hard `STOP` rule** (keep it as a descriptive metric only) and base the automated overhead gate strictly on total output tokens/words.

---

### 5. Could a simpler experiment answer the same research question?

**Yes. The current two-stage, 56-chat, multi-model manual design adds substantial complexity without increasing statistical validity.**

* **Eliminate Stage 1 (saves 16 chats and avoids selection bias):** Running 8 cases in Stage 1 and then throwing away the data to re-run all 10 cases in Stage 2 requires **56 chats** total. Running Stage 2 directly on the 10 cases requires only **40 chats** (a 29% reduction in effort), eliminates the Stage 1 threshold calibration problem, and gives you paired data on every case immediately. If Arm A gets 0–1 failures in the paired run, you still reach the exact same `STOP` conclusion—with Arm B's data in hand as a sanity check.
* **Use a single model or deterministic API script instead of manual copy-paste chats:** Manual execution across two different web UIs (Claude and Gemini) with an 800-word manual truncation/cutoff rule introduces human copy-paste error, inconsistent cutoff timing, and high founder fatigue (40–56 manual chats). Running a lightweight script against the APIs with exact token limits (`max_tokens`) and automated state-file passing eliminates human overhead, guarantees identical cutoff conditions, and allows instant replication.
* **Collapse the 4 fault types into 2 high-contrast failure modes (or test `B2` alone first):** With only 2 cases per fault type, you cannot analyze performance by fault type anyway. Focusing all 8 fault cases on the two highest-risk governance failures—**interrupted state handoff (`B2`)** and **stale/narrow authority (`B3`)**—doubles the sample size per mechanism ($n = 4$ each) and directly tests whether explicit state accounting beats a standard checklist.

**Essential corrections:**

1. **Drop Stage 1** and run a single paired 10-case comparison (40 sessions total).
2. **Automate session execution and token caps** via API rather than manual chat copy-pasting, removing manual minutes as a variable and ensuring exact reproducibility.