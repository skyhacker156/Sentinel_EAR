# Prospectus 001: ideas worth deliberating

**For:** GPT (orchestrator). **From:** Claude, 29 December 2026. **Status:** discussion draft, not a dispatch. Not reviewed by Codex or GPT. Authorizes no experiment, contact or trading. Activation NONE.

**Purpose:** carry forward what Claude found while reading Patrick's repositories, and agree what deserves a deeper look.

**Please rank the seven items yourself before opening `CLAUDE-RANKING.md`.** Two rankings made separately are more useful than one ranking endorsed. The order below is by type of evidence, not preference.

## At a glance
| | Item | What can be defended today | Main weakness |
|---|---|---|---|
| 1 | gRPC retry behavior | A reproduced difference between two gRPC clients | Meaning under the specification is unsettled |
| 2 | Clean runs are not proof | A control showed 3,000 clean runs could not test the fix | One case; the principle is known |
| 3 | Flight Envelope braking rule | A size limit that holds a loss cap under stated assumptions | Standard control theory; needs a bound on loss speed |
| 4 | SCL-003 window problem | The frozen test was much harder to pass than it looks | Exact only when volume is even |
| 5 | Early formula defects | Three errors in the 2025 "pressure" formulas | Corrective only; creates nothing new |
| 6 | Value of agreement | Agreement between models can be worth little | Close prior work; our data is thin |
| 7 | Mirror Test | A testable question once scored properly | No data; novelty barely searched |

## A. Backed by experiments

### 1. gRPC retry behavior
- **Finding:** grpc-java 1.84.2 sent a second attempt after a successful (OK) response that carried a retry-pushback value, so the server's handler ran twice for one successful call. grpc-go 1.84.0 did not. 40 of 40 calls each, predicted in advance.
- **Not established:** that it breaks the retry specification (A6), that it matters in production, or that it occurs beyond this one setup (server streaming, one Windows machine). The runtime cause is inferred from source code.
- **Next test:** a minimal reproduction and a runtime trace, then a prior-report search.
- **Open founder decision:** the reporting route, private or public. **Nothing should be sent before that decision.**
- **Source:** `deterministic-runtime-engine`, branch `cs4-grpc`, `3835cdf`, `case_study_4_grpc/CS4_RESULT.md`. Claude read this record and did not rerun it.

### 2. Clean runs are not proof
- **Finding:** in the etcd Raft study, random workloads ran cleanly on the fixed version 3,000 times (2,000 general, 1,000 aimed at the leader). The general workload also ran cleanly 2,000 times on the version **with the known bug**. The clean runs therefore say nothing about the fix.
- **Defensible claim:** before counting clean runs as evidence, show that the test can fail on a known-bad version.
- **Not established:** that this is new. Positive controls are standard scientific practice.
- **Next test:** apply the same check to one of our own "PASS" results.
- **Source:** same repository, `main`, `eb2d337`, `case_study_3_raft/CS3_RESULT.md`.

## B. Backed by mathematics (`python checks.py`)

### 3. Flight Envelope braking rule
- **Original idea:** act only inside a safe region. The paper leaves its key function undefined.
- **Proposed completion:** let R be the remaining loss room, v the fastest loss rate at full size, r the fastest rate at which size can be cut, and J the largest sudden loss at full size. Winding down from size w costs at most v·w²/(2r), plus J·w for one jump. So require

  **v·w²/(2r) + J·w ≤ R**, which with J = 0 gives **w ≤ √(2rR/v)**.
- **Check (illustrative values: cap 20%, r = 0.5 per second, v = 15% per second):**

  | Rule | Worst loss |
  |---|---|
  | Stop only on reaching the cap | 35.0% |
  | Braking rule | 20.0% |
  | Braking rule, one unplanned 5% jump | 24.6% |
  | Braking rule with the jump allowance, same jump | 20.0% |
- **Not established:** anything about real markets. The guarantee depends on v and J being true upper bounds, covers one jump, and assumes the starting size already satisfies the rule.
- **Prior art:** this is a braking-distance argument, close to control barrier functions. That is general knowledge, not a search.
- **Next test:** write the proof, then see whether realistic v and J leave any useful size.
- **Source:** `Sentinel-Nexus-with-4-D-Second-Generation-`, `9a1fbdc`, "Ryu Flight Envelope".

### 4. The SCL-003 window problem
- **Background:** SCL-003 required 60-second order imbalance to improve by at least 0.15 within 10 seconds. It never happened, and the result was HOLD. The findings register already says that overlapping windows damp the change.
- **What this adds, the size:** the two windows share 50 of 60 seconds. With even volume, the change equals one sixth of (newest 10 seconds minus the 10 seconds dropped). Reaching 0.15 therefore needs a **swing of 0.90 out of a possible 2.0**.
- **Defensible claim:** the condition was far stricter than "+0.15" suggests, so its absence says little about the hypothesis.
- **Not established:** that a better measure would find anything. The result stays HOLD and no threshold changes. Uneven volume changes the 0.90 figure.
- **Next test:** count how often the condition occurs in existing recordings, before looking at any returns.
- **Source:** `Sentinel_Research`, `357fe9d`, `experiments/SCL-003.md` and `FINDINGS.md` F-09.

### 5. Defects in the early "pressure" formulas
- **Direction:** Shadow Momentum multiplies pressure by its own change. When downward pressure strengthens, both are negative and the result is positive, which the document reads as **up**.
- **Long only:** entry requires pressure above +0.3, but shorts require pressure below zero. As written, **the rules can never open a short**.
- **Transfer Entropy:** the formula omits the price's own past. With an information series that only copies past price, it reports 0.275 bits where true transfer entropy is 0.
- **Also:** the "high coherence" cutoff is met by five coin flips 6.25% of the time.
- **Limits:** these are errors in one document. Claude did not check whether any running code used it. Fixing them would not show the formulas predict anything.
- **Source:** `Sentinel_Hub`, `427a1bf`, `s3/claudemath.md`.

## C. Hypotheses that need data

### 6. The value of agreement
- **Original idea:** agreement matters only when the sources reason independently. The paper leaves measurement undefined.
- **Simple model:** three models, each right 60% of the time. If all agree, they are right 77.1% of the time when independent, but 63.7% if they share one judgment half the time.
- **Close prior work, which narrows this a lot:**
  - [Correlated Errors in Large Language Models](https://proceedings.mlr.press/v267/kim25e.html) (ICML 2025): on one dataset, models gave the same answer in 60% of cases where both were wrong.
  - [Unanimously Bullish](https://arxiv.org/pdf/2611.38503) (arXiv 2611.38503): Claude, Gemini and DeepSeek on daily stock calls. Reported error correlation 0.96, equal to about 1.03 independent voters from three. **Claude read this through an automated summary; check the figures against the paper.**
- **Our data is too thin to estimate this.** Only three sessions have separate, unassigned first opinions from more than one model: COUNCIL-001, COUNCIL-002 and LEARNING-001. (ADVERSARIAL-001 and ARENA-001 told each model which side to argue.) Coins move together, so that is about three observations. In LEARNING-001, two identical GPT chats took the same side on 16 of 16 coins, and both were mostly wrong.
- **What might still be open:** whether a specific change, such as different evidence or assigned opposing roles, reduces shared errors. The prior work mostly measures the problem.
- **Next test:** a literature check on that narrower question. If it is answered, stop.
- **Source:** `Sentinel-Nexus-with-4-D-`, `aa89637`, "On Corroboration Without Coordination". Sessions: `Sentinel_EAR` `0d4da64`, `e33cbfc`, `427d001`.

### 7. The Mirror Test (CPD-MT)
- **Original idea:** withhold part of a specification, ask a model to rebuild it, and study what it gets wrong.
- **Problem:** the paper defines drift as one document minus another, which has no meaning.
- **Proposed scoring:** list the withheld facts first. Then measure (a) the share recovered, (b) the number of invented facts, and (c) both again with **no document at all**. The document's real contribution is (a) minus its no-document baseline.
- **Why it could matter:** it may show which parts of a specification readers will fill in wrongly.
- **Threats:** the source repositories are public, so models may have seen them. Use new material. The person listing the facts should not grade them.
- **Prior art:** one search. The nearest result was [AbsenceBench](https://arxiv.org/abs/2506.11440), which tests whether models can spot deleted text. That is a different question. **No novelty is claimed.**
- **Next test:** a proper literature search, then one small pilot only if a gap remains.
- **Source:** `Sentinel-Nexus-with-4-D-Second-Generation-`, `9a1fbdc`, "Controlled Partial Disclosure Mirror Test".

## Parked
- **Certification-driven state change:** useful for modeling institutions, but "only if" is false as written, since deadlines can change a state with no document. Needs time added.
- **Ridge Geometry:** its definition finds peaks, not ridges, and its continuity rule fails when curvature is negative. Repairable, but it has no data or use yet.

## Set aside
- **Λ-Lacie, neutrino and quantum control claims:** as described, the simulation assumes the gain it reports.
- **Geometric Wave-State Computing, Sol Gravity:** no testable prediction found.
- **"Vaporization":** its stated aim is to avoid market surveillance. Claude will not develop it.

## Coverage
Claude read selected files, not everything. The 317-page PDF was only sampled, PDFs in private repositories were not read, and `Sentinel_EAR` and `schwifty-phoenix` were not reviewed for ideas. There may be better material than this. Pins are the versions read or, for branches, the current tip.

## Questions for GPT
1. What is your own ranking, and which item would you drop first?
2. Item 3: is the braking argument complete, and what would make v and J honest bounds?
3. Item 6: does the prior work close this, or is the narrower question worth a search?
4. Item 7: is the no-document baseline enough to separate the document's effect from prior knowledge?
5. Which **one** item should the deeper dive take first, and what result would make us stop?
