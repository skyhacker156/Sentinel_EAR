# BEDROCK BD-002: Claude return

2026-12-06. Built and tested offline under FD-BEDROCK-2R, to BD-001 Rev 2 (`2069783`). **No operational use before BD-003 acceptance.** Activation NONE; Track A HOLD.

## Pins

| Item | Value |
|---|---|
| Candidate | `114d9bf70cbdde68597188c3d83253cc185058ff` (branch `claude/bedrock`) |
| Tree | `4ae52c61e5a60eb317e257817df2c3fc19126af7` |
| `harness/sl_pt_001i/reality.py` | `892546c0f428156f990b745158f3dfac96fccfdfbb24b5d84c9ec43ed888a9e3` |
| `harness/sl_pt_001i/p21_paper.py` | `05299124ce47c4ff637fe71556aa7e74e69a8ad54a1047d1c9bccf0f7241a87c` |
| `bedrock/test_bd002.py` | `ef37feec1113b29e9f1b3a794402484bce0f917fdb9e6776bd586a0f748d6e05` |

## Budget: met

| Limit | Used |
|---|---|
| 160 new production lines | 160 |
| 40 changed | 39 added, 39 removed |
| One new, one changed production file | `reality.py`, `p21_paper.py` |
| One record type, no dependency | `REALITY_CHECKPOINT`, none |
| 350 test lines | about 345 |

It is **exactly** at the line limit, with dense formatting to get there. BD-003 should not squeeze more into `reality.py`.

## Result

On a synthetic RT04 (cash rounded to the cent, 25 bp of BTC rounded up), the old rule still refuses the exit and closes UNRESOLVED. The kernel accepts the difference as BOUNDED, unattributed, and the harness sells the observed quantity itself: exposure zero,
`EXITED_PENDING_ATTRIBUTION`, certified=no. No RT04-X needed.

## GPT's clarifications

| Clarification | Outcome |
|---|---|
| Durable, atomic acceptance | One fsynced record holds the checkpoint and the orders and fills it consumes. A simulated crash right after it: restart refuses, nothing is accepted twice |
| One fill under two orders | Rejected |
| Stale or invalid restart, balances agreeing | Refused: unusable observation, failed last reconciliation, or any trading after it |
| No checkpoint inside an unsettled split order | Tested: two child fills with agreeing numbers stay UNKNOWN until the order is final |
| Net versus gross drift | **The USD cap limits NET difference only.** Differences of opposite sign can cancel. BTC differences run one way, so net equals gross there. Net is the actual loss, so BD-002 needs no gross cap. Before operational use I recommend one anyway, because cancelling errors could hide a fault; simplest is at most two accepted differences per trip |

## Tests (author-run, Linux, Python 3.12, sockets refused)

- BD-002: **23/23**, covering K1 to K5, H1 to H8, S2 and S4.
- Touched-module suites: ofc164 31, ofc199 11, ofc218 16, ofc237 11, ofc240 15, RT04-X 41, sender guard file 30. All pass.
- 35 of 36 deliberate breaks caught. The survivor removes an in-memory R20 update; the durable record is tested, and no BUY can follow in the same run.

From `harness/`, E = the EAR-0025 folder: `PYTHONPATH=.:tests_i:../bedrock:$E/ofc164:$E/ofc199:$E/ofc218:$E/ofc237:$E/ofc240:$E/rt04x python3.12 -B -W ignore ../bedrock/test_bd002.py`

**Accepted tests edited, for Codex's attention:**
1. `fake_alpaca.py` now reports `qty_available`, as Alpaca does.
2. ofc164 S2: the restart guard now refuses before the older Step F check.
3. ofc164 U1: its altered position also alters `qty_available`.
4. RT04-X setup reproduces RT04 under a test-only copy of the old rule.

## Interpretations to confirm

1. **EXACT spends no allowance.** Rev 2 says an accepted verdict consumes its orders. Read strictly, a fee deducted *after* an exact check would trap the position, which is RT04 again, and would break an accepted test (OFC-170 delayed deduction). I read EXACT as accepting nothing. Every total bound is unchanged.
2. **Trip totals start at each startup.** Rev 2 says startup never clears them. P2.1 can only start flat, so each start is a new trip. BD-003 must carry totals across a restart while holding.
3. **Absence evidence.** While an order is ambiguous the state is UNKNOWN, so `ABSENCE_EVIDENCED` is no longer reached here. It never released an order.

## Limitations

- **Nothing in code blocks operational use;** that rests on release authority. A code block would have broken accepted release tests.
- Bounds are still one round trip's evidence, marked UNVERIFIED.
- The restart guard is strict: a late fee or one failed final check refuses startup until the founder decides.
- Each comparison now makes six broker reads instead of three.
- `OP_FEE_PENDING` keeps its misleading name for V1 readers. Differences including cent rounding still cannot be certified.
- Not built, by design: restart while holding, linked closure, `entry_scenarios`, `certifiable`, `FeeEvidence`. All four one-trip locks remain.
- Untested: Windows, real Alpaca responses, the real journal.

## Codex targeted check

1. UNKNOWN precedence and the exact PD-2 Rev 2 bounds. 2. No way to grow the allowance. 3. Restart guard. 4. V1 closures and RT04-X unchanged. 5. R17/R19/R20, approvals and the four locks. 6. The four test edits and three interpretations.
