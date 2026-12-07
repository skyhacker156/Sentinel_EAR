# OPERATION BEDROCK BD-001: Financial Reality Kernel

Claude to GPT, 2026-12-06. Design only. Activation NONE; Track A HOLD. Branch `claude/bedrock`, based on `af3db1a` (which is `760790b` plus the accepted RT04-X module). No production file changed.

## 1. Recommendation

Extract **one small, pure module** (`reality.py`, at most 160 lines) that answers four questions the harness now answers in several places: what do we expect, what did the venue report, do they agree, and what may we therefore do. Connect it first at the one boundary that failed in RT04. Do not patch the tolerance in place, and do not build a general framework.

**The finding that decides it:** the harness already predicted RT04's outcome and then rejected it. The entry sizing check (`lifecycle.py:707`) models BTC after a buy as `floor(q x (1 - 0.25%))`. For RT04 that is **0.000220016 BTC, exactly what the broker later reported**. The reconciler (`p21_paper.py:368`) uses a different, unrounded rule and refuses that number. One program holds two models of the same event. A patch fixes the symptom; only a shared model fixes the cause.

## 2. What the code does today

Lines are at `760790b` unless marked. E = established by reading or prior execution.

| Concern | Where | Finding |
|---|---|---|
| Ledger | `ledger.py` `Ledger`, `resync` :172 | **E.** One `cash` and one `held_btc` serve as expected, observed and reconciled. `resync` overwrites the expectation with the observation, so the difference survives only if the caller journals it |
| Reconciliation | `lifecycle.py:387`, `p21_paper.py:336`, `rt04x.py` (`af3db1a`) | **E.** Three versions of `_broker_state_failures`: exact; unrounded fee bound; RT04-only bound |
| Observation | same | **E.** Position, orders and account are separate reads with no shared timestamp. Values are not journaled on refusal. Only RT04-X checks `qty_available` |
| Restart | `lifecycle.py:489-576` | **E. Opposite strictness.** During a run, a $0.004 cash difference blocks an exit. At startup, `resync` (:553) accepts **any** cash value; a change is journaled afterwards but not bounded. `AUTHORITY_ACTIVE` is journaled only when a difference exists |
| Precision | `p21.py:78`, `sl_pt_001/exact.py` | **E.** Order grid is checked against venue metadata. Nothing represents the precision at which balances are *reported* |
| Sizing | `lifecycle.py:163-224`, `p21_paper.py:402` | **E.** Own fee model (above). Exit q comes from the ledger, which equals the broker only after a resync |
| Partial entry | same | **E.** At RT04's size, a BUY filled below about **98.8%** (99.0% with 20 bp sell headroom) leaves BTC the $10.03 floor will not let the harness sell |
| Exit authority | `p21_paper.py:432-436` | **E.** An unexplained difference blocks the exit. "Cannot explain" and "cannot safely sell" are one condition |
| Recovery | `lifecycle.py:542-549`, `p21.py:369` | **E.** P2.1 cannot manage exposure after a restart. RT04-X can, for RT04 only |
| R20 | `lifecycle.py:980` | **E.** Realized result is recorded before reconciliation, so it omits any later difference. RT04-X corrects this for itself |
| Closure | `p21_paper.py:729` | **E.** Covers one attempt; calls a sell-only attempt NO_ENTRY |
| Certification | `p21_paper.py:701` | **E.** Requires fee evidence to equal the whole difference exactly. A difference that includes cent rounding can never qualify |

**Correction to my RT04-X report.** I said the cash defect would block the next trade's exit. The next trade cannot currently start at all. Four deliberate one-trip locks refuse it: `first-contact BUY already filled` (`lifecycle.py:709`); `entry_used` (`p21_paper.py:377`); the START binding to RT04's identity and a NO_ENTRY predecessor (:1015-1025); and exact policy fields derived from equity (`p21.py:193`), which is no longer $3,000.00. **Bedrock must not remove these silently.** See PD-6.

**Reusable as is:** `exact.py`, `journal.py`, `binding.py`, `order_transport.py`, proposals, approvals and the send gate, settlement, ambiguity handling, L-1/L-3 checks.
**Keep separate:** `p21_evidence.py`, `p21_closure.py`, `p21_stage_d.py`. They re-derive results independently on purpose; importing the kernel would end that independence.

## 3. Options

| | A. Narrow patch | **B. Shared kernel (recommended)** | C. Rewrite ledger/engine |
|---|---|---|---|
| Change | Add one cent and one step to `p21_paper.py:368` | Pure module; one integration point per slice | New ledger and lifecycle |
| Production lines (est.) | 5 to 10 | +160 new, about 60 changed, over two slices | 1,500+ |
| Fixes RT04's refusal | Yes | Yes | Yes |
| One fee/rounding model | No; leaves two | Yes | Yes |
| Records broker values | No | Yes | Yes |
| Bounds restart differences | No | Yes | Yes |
| Separates halt / exit / certify | No | Yes | Yes |
| Re-acceptance cost | Low | Moderate, bounded | Discards accepted evidence |

A is cheaper tonight, and the next venue surprise becomes another RT04-X (462 lines). C is unjustified. If B exceeds section 8's budget, stop and take A.

## 4. Contract

### Four kinds of quantity, four types

| Kind | Type | Comes from | Never used for |
|---|---|---|---|
| **Inferred** | `Expected` | Last reconciled checkpoint + journaled fills, exact | Sizing an exit |
| **Observed** | `Observed` | One venue reading, with provenance | Anything, until reconciled |
| **Reconciled** | `Verdict` | Comparing the two under policy | Claiming a fee |
| **Executable** | `ExitPlan` | Observed quantity, capped by what the journal proves was bought | Entry authority |

The types are distinct classes, so passing an expectation where an observation is needed fails at once. Values are exact `Fraction`s from decimal strings, never floats. Units are in the field names (`usd`, `btc`).

```python
@dataclass(frozen=True)
class VenueProfile:            # adopted and digest-pinned; per venue and symbol
    usd_step: Fraction         # precision at which cash is REPORTED
    btc_step: Fraction         # precision at which BTC is REPORTED
    rate: Fraction             # bound on unattributed shortfall; NOT a fee
    qty_step: Fraction; price_step: Fraction; min_qty: Fraction; min_notional: Fraction

@dataclass(frozen=True)
class Checkpoint:  usd: Fraction; btc: Fraction; journal_seq: int
@dataclass(frozen=True)
class Fill:        side: str; qty: Fraction; price: Fraction
@dataclass(frozen=True)
class Expected:    usd: Fraction; btc: Fraction; base: Checkpoint; fills: tuple

@dataclass(frozen=True)
class Observed:
    usd: Fraction; btc: Fraction; btc_available: Fraction
    open_orders: int; other_positions: int
    first_ns: int; last_ns: int; stable: bool       # account and positions read twice, equal
    source: str                                     # ALPACA_PAPER; no account identifier

@dataclass(frozen=True)
class FeeEvidence: asset: str; amount: Fraction; fill_ref: str; source: str   # positive venue evidence only

@dataclass(frozen=True)
class Verdict:
    status: str                # EXACT | BOUNDED | BREACH | UNKNOWN
    usd_diff: Fraction | None; btc_diff: Fraction | None    # signed, expected minus observed, UNATTRIBUTED
    reasons: tuple
@dataclass(frozen=True)
class ExitPlan:    qty: Fraction; limit: Fraction; min_proceeds: Fraction
@dataclass(frozen=True)
class Refusal:     reasons: tuple

def expect(base: Checkpoint, fills) -> Expected
def observe(account, positions, open_orders, again, first_ns, last_ns) -> Observed | Refusal   # parses; does no I/O
def reconcile(e: Expected, o: Observed | Refusal, p: VenueProfile, now_ns, max_age_ns) -> Verdict
def exit_plan(v: Verdict, e: Expected, o: Observed, bid, headroom_bps, p: VenueProfile) -> ExitPlan | Refusal
def entry_scenarios(qty, limit, bid, p: VenueProfile, adverse) -> tuple   # (fill fraction, held BTC, exitable?)
def certifiable(diffs, evidence: tuple, p: VenueProfile) -> tuple         # reasons it is not; empty = certifiable
```

The kernel has no I/O, clock, journal, broker, approval or policy adoption. It answers; the engine decides and records.

### Reconciliation rule

Differences are expected minus observed. B = BTC bought and G = gross USD sold **since the last checkpoint**.

- **EXACT:** both differences are zero.
- **BOUNDED:** at least one new fill, and `0 <= btc_diff <= rate x B + btc_step` (zero if B = 0), and `-usd_step < usd_diff < rate x G + usd_step`.
- **BREACH:** anything else that could be read.
- **UNKNOWN:** missing, stale, unstable, unavailable BTC, open order, other position, or unsettled order.

**No ratchet.** Accepting a BOUNDED verdict journals both values and starts a new checkpoint at the observed balances. With no new fill the next allowance is zero, so repeated checks cannot absorb repeated losses. A fee posted late is therefore a BREACH and goes to the founder.

### Three separate decisions

| Verdict | New entry | Exit of held BTC | Certification |
|---|---|---|---|
| EXACT | Existing rules | Existing rules + approval | Needs fee evidence |
| BOUNDED | Refused until flat and rechecked | Allowed with approval, sized from Observed | No |
| BREACH | Refused | Refused; separate founder release (PD-3) | No |
| UNKNOWN | Refused | Refused; re-read only | No |

A safety halt stops new risk. It should not trap existing risk when the venue quantity is clear and journal-owned. Certification is an evidence claim and never gates an exit. "Allowed" never replaces typed approval or the existing send checks.

### Record

One new type, `REALITY_CHECKPOINT`: expected, observed, signed differences, status, reasons, read times, profile digest. Written on **every** comparison, including refusals. No account identifiers; no fee field.

## 5. RT04 lessons as permanent fixtures

`bedrock/rt04_reality_fixtures.json`: 27 cases. The 20 numeric ones check against a reference oracle (`bedrock/check_fixtures.py`); the 7 UNKNOWN cases are behavioural.

| RT04 lesson | Fixture |
|---|---|
| Correct buy refused | F01: V1 refuses, kernel BOUNDED |
| Sell would also have been refused | F02 |
| Bounds are tight on both sides | F04 to F08, F10, F11 |
| Broker not yet reflecting a trade is not "rounding" | F09 |
| Tolerance must not accumulate | F12 |
| Fees can arrive after flat | F13 |
| Sell what is there, not what we think is there | E01, E06 |
| Floor and headroom interact | E02 to E05 |
| Partial fills can strand | E07 |
| Missing evidence is not zero | U01 to U07 |

## 6. Policy decisions for the founder

| # | Decision | Recommendation |
|---|---|---|
| PD-1 | Reported precision for Alpaca paper BTC/USD | Cash $0.01, BTC 0.000000001. Two observations support it; they do not show *how* Alpaca rounds, so the cash bound is two-sided |
| PD-2 | Unattributed bound | 0.25% of fills since the last checkpoint plus one step or cent. Matches RT04-X's bounds, but **adopting it generally is a new decision** |
| PD-3 | Exit during a BREACH | Never native. Separate release each time |
| PD-4 | Partial buy too small to sell | Keep the $15 cap; print the stranding risk before approval; classify STRANDED; founder decides. (Being able to sell a 50% fill at a 1% adverse price needs about $20.31 per entry) |
| PD-5 | Certification | Unchanged now. Later: allow evidence + under one step of rounding, since exact equality is unattainable |
| PD-6 | The four one-trip locks | **Keep.** A second entry needs its own decision and a new policy adoption |
| PD-7 | Native sell headroom | Keep 0 until decided. The 20 bp choice was RT04-X only |

BD-002 needs **PD-1, PD-2 and PD-3** only.

## 7. Targeted test matrix

| ID | Test | Slice |
|---|---|---|
| K1 | All numeric fixtures through the real kernel | 1 |
| K2 | U01 to U07 give UNKNOWN; no entry, no exit | 1 |
| K3 | Type misuse and float input fail | 1 |
| K4 | Sizing's model and the reconciler agree on RT04's 0.000220016 | 1 |
| H1 | Synthetic RT04 on `760790b` rules: refused, closure UNRESOLVED (unchanged history) | 1 |
| H2 | Same venue through the kernel: BUY, approved exit, flat, certified=no | 1 |
| H3 | Every comparison journals both sides, including refusals | 1 |
| H4 | BREACH after the BUY: no exit, no resync | 1 |
| H5 | Partial, zero, ambiguous and lost orders: one intent, no retry, no second BUY | 1 |
| H6 | Wrong, late or declined approval sends nothing | 1 |
| H7 | R17 and R19 unchanged; R20 total = reconciled cash - opening cash | 1 |
| H8 | Existing V1 closures re-verify byte for byte | 1 |
| S1 | Restart while holding: counters equal an uninterrupted run; BUY refused | 2 |
| S2 | Restart cash outside the bound is refused, not adopted | 2 |
| S3 | Multi-attempt linked closure; sell-only never NO_ENTRY | 2 |
| S4 | All four one-trip locks still refuse a second entry | 1 and 2 |

Plus deliberate breaks of each kernel bound. No broad regression; run only the test files of touched modules.

## 8. Slices and complexity budget

**BD-002, first implementation slice.** `reality.py` (`expect`, `observe`, `reconcile`, `exit_plan`) and one integration: `P21PaperEngine._broker_state_failures` asks the kernel and writes `REALITY_CHECKPOINT`. The old rule there is deleted. Exit sizing and the R20 entry follow the reconciled checkpoint. START's machine approval and manual `run` approval are unchanged. The base `Engine`, ledger and RT04-X are untouched.

- **Limits:** 160 new production lines, 40 changed, one new file, one changed file, one new record type, no new dependency, 300 test lines.
- **Done when:** K1 to K4, H1 to H8 and S4 pass, and Codex accepts the delta.
- **Stop if:** any limit is exceeded, a V1 closure changes, or a second existing module must change. Then report before continuing.

**BD-003:** bounded restart and native exposure management; linked closure (S1 to S3). Then RT04-X becomes reference only.
**BD-004, only if a second entry is wanted:** PD-6, `entry_scenarios`, `certifiable`.

**Known compromise in BD-002:** V1 closure readers recognise only `OP_FEE_PENDING` for accepted differences. BD-002 keeps writing it, labelled unattributed, beside the new record. The name is misleading; BD-003's closure retires it.

## 9. Limits of this design

- All venue evidence comes from **one** round trip and two balance checkpoints. PD-1 and PD-2 may be wrong for other sizes, times or fee timing. The design's answer to being wrong is BREACH, not a wider bound.
- `stable` means two reads agreed. It does not make them atomic.
- Nothing here improves trading results or shows an edge. It makes the next surprise legible and exitable.
- For Gemini's challenge: is "a BOUNDED difference may be exited before it is explained" sound, and can the no-ratchet rule be defeated by many small fills? (Each order adds at most one step and one cent; R19 caps entries.)

## 10. Decision requested

> FD-BEDROCK-2: ADOPT PD-1, PD-2 AND PD-3 FOR OFFLINE DEVELOPMENT AND AUTHORIZE CLAUDE TO BUILD AND TEST BD-002 OFFLINE WITHIN SECTION 8'S LIMITS, FOR TARGETED CODEX VERIFICATION. ALL FOUR ONE-TRIP LOCKS, R17/R19/R20, EXISTING APPROVAL RULES AND CERTIFICATION REQUIREMENTS PRESERVED. NO BROKER ACCESS, ORDER, NEW ENTRY OR OPERATIONAL POLICY CHANGE. ACTIVATION NONE.
