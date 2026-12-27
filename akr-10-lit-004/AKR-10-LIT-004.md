# AKR-10-LIT-004 | Journal-version source recovery and reconciliation

Sentinel Labs / Subutai / AKR-10-LIT-004 · Claude · 26 December 2026. Source recovery and reconciliation only. No subgroup enumeration, implementation
or simulation. Earlier AKR-10 files are unchanged. **Activation NONE.**

## Return: HOLD, because the journal full text was not recovered

The deciding source, J. Graph Theory 91(1):35–52 (doi:10.1002/jgt.22419), could not be inspected. No primary-source inspection of the revised manuscript
took place. Everything below comes from metadata, the journal abstract, fetch-tool accounts of other sources, and memory where marked.

## 0. Recovery attempts

| Route | Result |
|---|---|
| ResearchGate page supplied by the founder | Title, abstract, figure captions and a **"Request full-text" button only**. No body, figures or proofs |
| doi.org to Wiley Online Library | Fetch failed at the site (client error). Paywalled per the earlier record |
| OpenAlex | Two locations: Wiley (not open access, no PDF) and arXiv 1603.04412 (submitted version). No other free copy listed |
| arXiv | Only **v1** (14 March 2016) exists. No author-posted revision |

**Inaccessible, precisely:** the revised body text; the revised §5 / Remark 5.2 (the open-type statement); the revised Hasse diagram; Appendix Theorem A.1;
the figures of edge orbits; any new or changed Oliver-group or p-group analysis.

## 1. Do I₂, I₄, I₅, I₆, I₈ remain unresolved?

**Probably, but not confirmed in the revised text.**
- **For:** the journal abstract still says the 10-vertex case "is still unsolved" and that the results give "conditions on potential counterexamples"
  (Semantic Scholar record). Later citing works describe the conjecture as open:
  - Ganz, *Evasiveness at Every Order for Graph Properties Increasing under Homomorphisms*, Hexagon 2612.05897, Dec 2026 (read in part through a fetch
    account): "The unrestricted Aanderaa–Karp–Rosenberg conjecture remains open." It cites Angel–Borja only for orders twice a prime, with no 10-vertex
    resolution in the part read.
  - The 2025 Uniandes thesis supervised by Angel calls the conjecture unresolved in general (abstract only).
- **Against certainty:** the revision is not identical to v1. The v1 abstract says "some lower bounds for the dimension"; the journal abstract says
  **"a new lower bound"**. So the bound changed. Whether the type list changed too is unknown.

## 2. Did the revision complete any subgroup search?

**Unknown.** Nothing visible addresses it. The founder's earlier evidence says the revision combined its approach with Engström's without resolving the
case. That is consistent with a combination, not a completed search, but it remains uninspected.

## 3. The exact Oliver and Smith hypotheses

- **Oliver, fixed-point form, verbatim from a primary text** (Miller, *Evasiveness of Graph Properties and Topological Fixed-Point Theorems*,
  arXiv:1306.0110, Theorem 1.2, read through a fetch account): for a **collapsible** complex and a finite group G with "a normal subgroup G′⊆G, whose size
  is a power of a prime, such that G/G′ is cyclic", every action of G has a fixed point.
- **Oliver, Euler-characteristic form, from memory, not verified in a primary text:** for G with a normal p-subgroup P and G/P cyclic, acting on a
  ℤ_p-acyclic finite complex X, χ(X^G) = 1. Oliver's full class also allows a further q-group extension. Which form Angel–Borja use is in their unread
  §2 to §4.
- **Smith, from memory, not verified:** a p-group acting on a ℤ_p-acyclic finite complex has a ℤ_p-acyclic fixed complex.
- **Chain used** (KSS, consistent with Miller): nonevasive implies collapsible, which implies ℤ-acyclic and hence ℤ_p-acyclic for every p.

**Before any further work, the Euler-characteristic and Smith statements must be taken verbatim** from Oliver 1975, KSS 1984 or Miller Chapter 4. The
fetch reached only the first 400,000 of 1,041,771 characters of Miller and did not include Chapter 4.

## 4. Is the finite subgroup-exclusion problem still valid?

**Yes, as a well-posed problem**, with one condition carried from AKR-10-LIT-002 §7:
- Δ_P^Γ is built from the Γ-orbits of the 45 edges. Its faces are the unions of orbits that form graphs in P.
- Membership of Γ-invariant graphs **outside** the ten 25-symmetric graphs is unconstrained by the type. So Q(I) must hold for every downward-closed
  choice of those graphs consistent with the type.
- Taking the order ideal of the ten graphs alone would make the test invalid. It would exclude types without justification.
- Each Γ gives a finite check. **No change is needed in light of the recovered material.** Its novelty depends on §2.

## 5. Does later literature resolve or obstruct the route?

**Nothing found that resolves it. Nothing found that obstructs it.**

| Citing work | Bearing |
|---|---|
| Csernák & Soukup, J. Graph Theory 2023 (doi 10.1002/jgt.23042) | Infinite vertex sets only. None |
| Elusive properties of countably infinite graphs, J. Symbolic Logic (arXiv 2503.11798) | Infinite only. None |
| Ganz, Hexagon 2612.05897 (Dec 2026) | Proves evasiveness for a restricted class (properties increasing under homomorphisms). Says the general conjecture is open. Its only n = 10 content is an illustration. The last 40,000 characters were not read |
| Xing et al., *Agentic Group Evolution*, arXiv 2612.00750 (Dec 2026) | Cites Angel–Borja. Abstract makes no evasiveness claim. **Full text not read: the fetch was refused** |

Crossref lists 1 citation, OpenAlex 5 and Semantic Scholar 4. The lists are incomplete, and they could not be reconciled.

## 6. What would clear the HOLD

1. **The journal PDF.** Two lawful routes: the ResearchGate "Request full-text" button (an author request), or library access to doi:10.1002/jgt.22419.
   Needed: §§2–5, Remark 5.2, the Hasse diagram and Appendix A.1.
2. **Verbatim theorem statements** of Oliver's χ form and Smith's theorem, from Miller Chapter 4 or the originals.
3. **One look at 2612.00750's text,** to rule out an AKR-10 claim by an AI discovery system.

**Exit rules (unchanged):**
- If the revision leaves the five types open and no subgroup search is completed, the next return can be ADMIT for mathematical feasibility consideration
  of Q(I).
- If it excludes types or completes the search, re-scope to whatever remains, or STOP.

## Sources

- Angel & Borja, J. Graph Theory 91 (2019) 35–52, doi:10.1002/jgt.22419. Metadata and abstract only
- Angel & Borja, arXiv:1603.04412 v1. Abstract seen today; earlier fetch accounts in AKR-10-LIT-002-R
- Miller, arXiv:1306.0110 (Foundations and Trends in TCS 7(4), 2011). Theorem 1.2 through a fetch account
- Kahn, Saks & Sturtevant, Combinatorica 4 (1984) 297–306, doi:10.1007/BF02579140. Not read
- Csernák & Soukup, doi:10.1002/jgt.23042. Abstract
- Ganz, hexagonmath.org/pdf/2612.05897. Fetch account, first 100,000 of 140,067 characters
- Xing et al., arXiv:2612.00750. Abstract only

AKR-10 remains PARKED under HOLD. All STOP dispositions are preserved. **Activation NONE.**
