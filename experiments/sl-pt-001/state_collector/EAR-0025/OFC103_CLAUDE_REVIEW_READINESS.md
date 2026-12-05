# OFC-103 — Claude review readiness (FD-102B), candidate not yet published

Activation NONE. Synchronized at GPT `b9c8b78` (OFC-103 active; FD-102A `774197c`; FD-102B `4ec37ae`).

## Status

**No Codex P2.1 candidate is published.** `codex/ofc-044-stage-d` head is still `9799151` (spec), and no new Codex branch exists. Candidate review is **blocked on publication**, not on a defect. The engine-route tool update (`ofc087_stage_d_engine_route.py`) depends on the candidate's policy and sizing API, so it is deferred until the candidate exists.

## Prepared within authority: independent P2.1 oracle

| File | SHA-256 |
| --- | --- |
| `ofc103_p21_oracle.py` | `d07b944c70b1ce1fd5f209cdd3d3e7f3ad158be4f8b250179fe00140c4687c9c` |
| `ofc103_p21_oracle_selftest.py` | `0cad5c1d9e6e87bffb608912d4e080f82bcc45dd4a6f9f913234ee28bd4f885e` |

- **Derivation:** from the spec (§1–3), FD-102A and the OFC-102 timing clarification only. It uses exact `Fraction` arithmetic, with no engine import, network or credentials. It is a reference to diff the candidate against; it is not an implementation.
- **Encoded rules:**
  - section 2 sizing (L_buy, L_stress, Q_strict, Q_exit, Q_buy, Q_net, reservation);
  - the BUY-send headroom predicate (exact, per P2 `lifecycle.py:86-87`), with stress on the fresh bid only;
  - FD-102A 1/2/7 BUY predicates;
  - FD-102A 6 EXIT exception (ON, OFF gives an incident, second EXIT refused, unapproved refused);
  - Q_hi never used as a sellability floor;
  - the residual taxonomy FLAT / ELIGIBLE / BELOW_QUANTITY / BELOW_NOTIONAL / UNRESOLVED;
  - deadline `start + min(4 s, remaining auth)`, with discard at or after the monotonic stop or the UTC deadline;
  - metadata age `0 ≤ age ≤ 15 s` from receipt;
  - pre-intent kill versus post-intent NOT_SENT.
- **Self-test: 15/15 PASS, exit 0. Author-run only, not self-certified.** Per OFC-103, GPT executes it independently: `python -I ofc103_p21_oracle_selftest.py`.
- **Independent reproduction:** Codex's §2 sensitivity table (30000/44093/100000 → 0.000339248/0.000230816/0.000101773 BTC, reservation 10.21) is reproduced exactly. Q_strict is dominated by the notional branch at every $500 step in $30k–$100k.

## Review plan when the candidate pin lands

1. Exact pin, tree, archive SHA-256 and diff scope versus `ac66815`. Legacy P2 bytes and evidence unchanged.
2. Run the author suites independently. Diff the candidate against the oracle on the §6 acceptance matrix plus the boundary sweeps (Q_hi±dq, Q_strict±dq, cent edges, 15 s ± ε, deadline at or after stop).
3. **OFC-102 specific checks:**
   - the effective stop is a total connect/headers/body deadline;
   - the 4 s value is bound to auditable configuration;
   - no silent extension;
   - the exact residual-to-milestone mapping (N-2);
   - no stale dust short-circuit at `operational.py` 90/94/112;
   - no claim of atomic reads or venue acceptance.
4. **Adversarial checks:**
   - m flips across Q_hi between proposal and send;
   - metadata valid but for the wrong instrument or account;
   - an absent H_obs;
   - EXIT on residual with m changing;
   - a replayed approval.
5. Update the engine-route tool for P2.1 only. GPT executes it independently, plus the standalone verifier with new and historical fixtures.

## Blockers

Only the Codex candidate publication. No operational release, broker contact or policy adoption.
