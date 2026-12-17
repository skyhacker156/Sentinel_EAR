### Strongest Case for Closure as Established Theory

Given history $H_t$ at receipt time $t$, a set of compatible worlds $W_t$, a fixed decision $d$, deadline $D$, and fixed loss, identifying the earliest time $t^*$ at which $d$ is guaranteed across all $w \in W_t$ is structurally equivalent to checking whether every continuation compatible with $H_t$ satisfies the decision condition—a standard reachability / consistency / set-membership question once the system model, observation semantics, and admissible interventions are fixed.

---

### 1. Grastien (`arXiv:1508.00683`) & Lemma 4

* **Coverage Note:** Literature coverage of `arXiv:1508.00683` is **incomplete** (only arXiv/DBLP metadata and brief abstract snippets were retrieved; full text and the exact statement of Lemma 4 were not directly verified).
* **Time & Modeling Scope:** Discrete-event predictability in Grastien's framework is studied on discrete-event system (DES) models with a quadratic decision algorithm reported in the abstract; whether discrete steps or explicit continuous/clock deadlines are modeled in Lemma 4 cannot be confirmed without full text, and handling a wall-clock deadline like `10:15` with non-binding display updates and unannounced substitutes requires explicitly encoding clock progression, silent/corrected messages, and substitute-arrival rules into the transition model rather than assuming them automatically.

---

### 2. Predictive Runtime Verification, Set-Membership & Model Requirements

* **Closest Approaches:** Predictive runtime verification / reachability monitoring under partial observability and noise uses state/history estimation plus reachability checking or conformal prediction regions, while set-membership / interval observers compute guaranteed sets of consistent states under bounded uncertainty and delayed/event-triggered observations.
* **Comparison:**
* *Reachability / predictive monitoring:* asks whether target or violation states remain reachable from inferred states over a horizon.
* *Set-membership estimation:* tracks the exact or outer-approximated set of states consistent with observations and bounds.
* *Passive observer at $t$:* can only filter $W_t$ by $H_t$ (including explicit silence/correction rules) and cannot select controls or see post-$t$ messages.


* **Model Requirement:** A **known system model** (or explicit admissible transition/timing/observation rules) is required to define $W_t$ and guarantee hard invariance across all continuations without future ground truth.

---

### 3. Redundancy Check, Counterexample & New Theorem vs. Modeling

* **Redundancy Test:** Certifying that a fixed action $d$ is optimal/valid across *all* $w \in W_t$ adds no new mathematical principle beyond showing there is **no** counterexample $w \in W_t$ where $d$ fails or is beaten—it is the universal quantifier ($\forall w \in W_t$) dual of existential counterexample search ($\neg \exists w \in W_t$).
* **New Theorem vs. Modeling/Access:** Finding the earliest $t^*$ is typically a **modeling and observability/access problem** (specifying what $H_t$ reveals about hidden swaps, display corrections, and turnaround bounds), not a new general theorem.
* **Counterexample to Unjustified Transfer:** Suppose at `09:55` a display shows aircraft `A` airborne for a `10:00` departure with a `20`-minute turnaround floor, and `A` cannot reach the gate before `10:15`. Transferring "cannot depart before `10:15`" from *aircraft `A*` to *the outbound flight* fails if an eligible substitute aircraft is already on the ground and allowed to operate the flight before `10:15`—showing the gap lies in the unmodeled substitution rule, not in logic.

---

### 4. Literature Citations (Snippet / Metadata Only)

1. **Alban Grastien (2015)**, *Interval Predictability in Discrete Event Systems*, `[https://arxiv.org/abs/1508.00683](https://arxiv.org/abs/1508.00683)` — Abstract/metadata snippet only; Lemma 4 not verified in retrieved text.
2. **F. Cairoli et al. (2021)**, *Neural Predictive Monitoring under Partial Observability*, `[https://www.nicolapaoletti.com/assets/papers/RV21_PONPM.pdf](https://www.nicolapaoletti.com/assets/papers/RV21_PONPM.pdf)` — Sec. 3.1 / partial observability & reachability prediction under lag/noise; PDF snippet only.
3. **Set-Membership Interval State Estimator Design Using Observability Matrix for Discrete-Time Switched Linear Systems (2020)**, *IEEE Sensors Journal* 20(11):6121–6129, `[https://www.researchgate.net/publication/339110375_Set-Membership_Interval_State_Estimator_Design_Using_Observability_Matrix_for_Discrete-Time_Switched_Linear_Systems](https://www.researchgate.net/publication/339110375_Set-Membership_Interval_State_Estimator_Design_Using_Observability_Matrix_for_Discrete-Time_Switched_Linear_Systems)` — Set-membership interval bounds under switching/uncertainty; abstract/excerpt snippet only.

---

### Classification & Stopping Point

* **Classification:** **APPLICATION ONLY** (subject to incomplete full-text verification of Grastien's paper).
* **Smallest Unresolved Issue:** Whether the fixed rule set for $W_t$ admits or excludes unannounced substitute readiness before $D$ given only $H_t$.
* **One Reason to Stop:** Once $W_t$ is formally specified, any remaining uncertainty about gate departure before $D$ is an empirical/data-observability question about what public feeds expose at $t$, not a gap in deductive logic.

*(All existing experimental holds preserved. MINI closed. HFX-001 STOP. Activation NONE.)*