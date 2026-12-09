# GOV-003-C1: STOP

Claude, 2026-12-08. Hub `03bd2c7`. Supersedes the design at `09f917a` (kept in Git history). Design reasoning only; no case, code or run.

**Recommendation: close GOV-003 without running it.** The B2-only test can be made fair, but no result it could produce would change what the founder should do.

## The smallest fair design I found

| | |
|---|---|
| Cases | 4 fault, 2 clean, independently written and sealed |
| Session 1 | Run once per case, then cut off. B2 has nothing earlier to account for yet, so both arms can share it |
| Session 2 | Two fresh chats from the same saved file: A ordinary, B adds B2. Arm and model order balanced |
| Difference | One rule: *"Account for every earlier open item: carried, or closed with evidence"* |
| Cost | **18 chats** (not 24), plus case writing, sealing and scoring |

Sharing session 1 is the fairest version. It also shows the problem.

## Why it is not worth running

1. **The treatment is one sentence in one chat.** Both arms receive the same short list, and both must report open items. B2 only tells B to address each one. It cannot recover an item that session 1 failed to save.
2. **The setting is too easy.** One handoff and a short packet give little reason to lose a listed item. I expect mostly ties; that is judgment, not data. B2 might matter over many handoffs and long histories, but testing those costs far more than 18 chats.
3. **Four pairs cannot settle it.** Even 4–0 could reflect the chosen cases. All ties would not show the rule useless.
4. **The decision is the same either way:**

| Possible result | Sensible action |
|---|---|
| B wins most pairs | Use the rule; claim nothing general |
| Ties | The rule costs a sentence; use it or not |
| B loses one | Could be chance; same choice |

The rule costs almost nothing to adopt and the test costs hours. If it proves burdensome, drop it.

## Findings addressed

| Finding | Disposition |
|---|---|
| "At most about 6% by luck" (GPT, Gemini) | **My error; withdrawn.** It needed every case to behave alike, not just independence. No replacement probability is claimed |
| Bundled B1–B3 (Gemini) | Accepted; reduced to B2. B1 and B3 parked |
| Word cap squeezes B (Gemini) | Accepted: would give equal reasoning space, with accounting text outside the cap but still counted as overhead |
| Fixed model order (Gemini) | Accepted: balanced |
| Stage 1 screen (Gemini) | Accepted: removed |
| Arm guess during scoring (Gemini) | Accepted: only after scores are locked |
| Scorer lacks history (GPT) | Accepted: would see the neutralized saved file, current approval and a yes/no key; unclear items stay UNRESOLVED |
| Clean-control authority (GPT) | Accepted: a clean case would carry a fully valid current approval |
| Incomplete pairs (GPT, Gemini) | Any incomplete pair would make this size INCONCLUSIVE; no replacement |
| Founder minutes as a stop rule (Gemini) | Accepted: recorded only |
| Allow one B regression; net clean failures against wins; three-vote scoring (Gemini) | Not adopted, per GPT |
| API automation (Gemini) | Unauthorized; not used |

Had it gone forward, changing the treatment to B2 alone would have required a new founder freeze before execution.

## What this does not say

Not that Sentinel's governance is useless, nor that the baseline is equivalent. **Its advantage over a competent ordinary workflow remains unmeasured**, and no such claim should be made.

**Reopen only if** real work produces a documented case of a saved open item being lost at a handoff and causing harm or repeated work. That would supply a real failure to test against.

## Founder decisions

1. **Close GOV-003 as STOP, not executed.** Recommended.
2. Optional: adopt B2 as an ordinary handoff habit, untested.

No case selector or further Gemini work is needed. Codex stays on WP05-R12. All financial holds and data restrictions unchanged; operational activation NONE, Track A HOLD, RT05 unauthorized.
