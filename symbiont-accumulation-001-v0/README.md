# SYMBIONT-ACCUMULATION-001-V0 | Bounded v0 build

Authorized by founder dispatch SYMBIONT-ACCUMULATION-001-V0 (design `d1ce191`). Claude, 26 December 2026. **Activation NONE.**
Stops here, at presentation for founder evaluation. No downstream research executed.

## Files

| File | What it is |
|---|---|
| `record_adapter.py` | Read-only indexer of the Sentinel record. It takes the latest version of each `.md` across `origin/*`, and checks a quote verbatim against git |
| `v0.py` | Claim cards, the link list, the four-category gate (with STOP and seal guards), and the renderer |
| `ledger.jsonl` | Append-only output: 16 cards and 19 links, each with its gate decision |
| `PERSPECTIVES.md` | Source-by-source perspective diffs for the three questions, plus a rating line for the founder |

To re-run: `cd symbiont-accumulation-001-v0 && python3 v0.py` inside a Sentinel_EAR clone with all `origin/*` branches fetched.

## Bounds kept

- **Cards:** 3 questions × 3 sources, 16 cards in all, against a cap of 30 per source per question.
- **Sealed data:** the record adapter skips every non-markdown file and every path naming the ENG-001-A seal or a holdout. Cards carry no market data.
- **STOPs:** every link touching a STOP card carries "STOP preserved, not reopened". Opportunities touching one must carry a note saying why nothing is reopened, or they are rejected.
- **Expenditure:** zero. The interpreter is Claude in this session. There are no API calls, accounts or authentication.
- **Prototypes:** existing prototypes are untouched.

## Departures from the `d1ce191` design (stated, not hidden)

1. **The third source is not OpenAlex.** The workspace shell cannot reach api.openalex.org or en.wikipedia.org (network policy), and my fetch tool would not open
   composed API URLs. The literature cards come from scholarly pages found by web search: PubMed Central, arXiv and PNAS records. Each locator is a PMCID, DOI or arXiv id.
2. **No Wikipedia revision ids.** The fetched pages did not expose them. Locators are page URLs, retrieved 26 December 2026.
3. **Quote provenance has two tiers.** Record cards are **git byte-matched** (path and line in the ledger). Wikipedia and literature cards are **transcribed from tool output,
   not byte-verified**. If en.wikipedia.org and api.openalex.org are allowed in the workspace, `v0.py` can be extended to re-fetch and byte-match them.
4. **The GPT Wikipedia prototype's adapter was not used.** It is not accessible from here, so Wikipedia was read directly. The prototype is unchanged.
5. **The gate's fourth category is renamed** from "new research proposition" to **"falsifiable research opportunity (novelty not assessed)"**. The dispatch forbids inferring novelty
   from empty searches, and nothing was promoted to `open`. That needs the founder.

## Gate decisions worth noting

- **Q1-5** (the same parameter-cost term appears in BIO-MARKET C1 and INFERENTIAL-ADVANTAGE) was proposed as factual. It was downgraded to analogy because the quoted spans do not
  state the identity. It is checkable, and should be promoted only after an independent check.
- **Q3-5** (a contradiction inside Sentinel: "independent" cross-model verification against the record's own evidence of correlated model errors) is admitted as a factual
  juxtaposition. That reduced independence **matters for judgment reviews** is an interpretation, stated as such.

Author's build, not independently reviewed.
