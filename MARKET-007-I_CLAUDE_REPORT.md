# MARKET-007-I — Temporal price and liquidity reconstruction (Claude)

Sentinel Labs / Subutai / MARKET-007-I · 17 December 2026 · Bounded offline implementation on base `532944a`.

- Synthetic tests only. No acquisition, credentials, broker access, optimization, delay selection, threshold search or financial execution. Activation NONE.
- **Unchanged files:** the frozen files and the MARKET-005-I policy code are byte-unchanged.
- **Tests:** 141/141 pass on Python 3.12.3 and 3.13.18; 14 are new.

## What it does

`market002/recon.py`, `market002/recon_run.py` and `market002/run_market007.ps1` work as follows.

1. **Release gate (before any derived result).**
   - The archive's digests and seal are verified; the seal must equal the expected seal.
   - For each MARKET-005-E ledger (`ledger_A/B/C.jsonl`), four checks must pass:
     - the hash chain is valid;
     - the HEADER date and seed equal the archive's;
     - the declared policy matches the file name, so swapped files are caught;
     - A's SHA-256 equals the reference `0c3a9fc8…`. B and C must equal supplied SHA-256 values, or, if none are given, be **re-derived from the archive** with the MARKET-005-I policy replay and match byte for byte.
   - The reconstruction must then **reproduce every RESOLVED frozen outcome** in all three ledgers: selected and placebo legs, ℓ = 30 and 60, to the ledger's 4-decimal precision.
   - Any failure writes `GATE.json` (STOP) only and exits with code 3.
2. **Quote state.** The archive is applied to the frozen `Sym` structures. No scoring and no decisions are made.
   - An as-of quote is USABLE only under the frozen rules: age ≤ 2 s, exchange time ≤ receipt + 2 s, 0 < bid < ask, and not halted.
   - Otherwise its state is NO_QUOTE, STALE, SKEW, INVALID or HALTED, and **no older quote is substituted** (no forward fill).
3. **Per event:** every ALERT in A, B and C, for the selected leg and the placebo leg.

## Coverage of the ten required records

| # | Record | Where |
|---|---|---|
| 1 | Bid, ask, midpoint, spread, quote age | At −300, 0, 5, 10, 15, 30, 45, 60, 90, 120, 300, 315, 330, 345, 360, 390, 420 s, with state. One-second path −300…+420 s in `paths.jsonl.gz` (state, bid, ask, age) |
| 2 | Signed and absolute movement | Midpoint change from 0 to each offset; signed and absolute grid returns |
| 3 | Fixed-entry / fixed-exit decomposition | Fixed grid: entries 30, 60 × exits 330, 360. Symmetric decomposition of R(60,360) − R(30,330) into an entry effect and an exit effect, which add up exactly to the total. Computed for midpoint and for long touch |
| 4 | Modeled long-side execution and frozen fees | Buy at entry ask, sell at exit bid; net of the frozen 0/1/2 cents per side on $15 |
| 5 | Favorable / adverse excursions | Usable seconds in (entry, exit] for every grid cell, with usable-second share |
| 6 | Spread contraction / expansion | Spread at entry and exit and its change per cell; change from 0 at every offset; maximum expansion and contraction on the post-decision path |
| 7 | Missingness and stale-quote intervals | State counts per offset; missing grid cells with entry/exit state; longest unusable run after decision; usable share |
| 8 | Unique vs observer-weighted | Both reported separately per policy × window (matched 10:30–15:30, full session) × leg, plus by observer |
| 9 | Leave-one-event / leave-one-symbol-out | For every grid cell (midpoint and long touch) and both decomposition totals: the event-dropped minimum and maximum (with the event identified), leave-one-symbol-out, drop-largest-1/2/3, the three largest events, and the top-3 share of the sum |
| 10 | Decision-time vs retrospective | Each event has a `decision_time` block (ledger features plus quotes at −300 and 0) and a `retrospective` block (everything after p). A test shows decision-time content is identical when only post-decision data differ |

**Spread vs midpoint movement.** Grid returns are also given in log basis points, where the identity *log mid − entry half-spread − exit half-spread = log long touch* holds exactly. Modeled performance therefore splits cleanly into midpoint movement and spread cost at each end.

**Temporal concentration.** Events are counted by session-hour, by minutes since renewal and by symbol.

## IEX vs consolidated liquidity (stated in every output)

- All quotes are **IEX top of book** as archived. Receipt time equals the exchange timestamp, after the post-revision tape.
- Spreads, quote ages and unusable intervals describe **IEX quoting behaviour**, not consolidated (NBBO) liquidity.
- Modeled fills at IEX bid and ask may be better or worse than the consolidated market.
- An unusable IEX quote does not mean the market was illiquid.

## Founder-local execution (Windows PowerShell 5.1, Python 3.12)

```powershell
powershell -ExecutionPolicy Bypass -File market002\run_market007.ps1 -Archive D:\path\sealed_archive_20261217 `
    -Ledgers D:\path\m005e_out -Out D:\path\m007i_out [-ExpectLedgerB <sha256>] [-ExpectLedgerC <sha256>] [-NoPaths]
```

- The seal and the A reference are built into the script.
- Without the B and C hashes, two extra replays re-derive those ledgers.
- **Outputs:**
  - `GATE.json`, `summary.json` and `SUMMARY.md` hold aggregates only and can be relayed.
  - `events.jsonl.gz` and `paths.jsonl.gz` contain IEX prices: **keep them local**.
- **Synthetic run:** 69k records with all three ledgers takes about 2 s; 456 frozen outcomes reproduced with 0 mismatches.
- **Real session:** expect about one archive load and frame application, plus about 0.7k events × 721 seconds of lookups. No scoring replay is needed unless B and C are re-derived.

## Points the audit should know

- **Off-diagonal cells are not frozen windows.** (30, 330) and (60, 360) are the frozen windows. The off-diagonal cells (30, 360) and (60, 330) have **different holding lengths** (330 s and 270 s). The "exit effect" therefore combines exit clock time with a longer hold. That is reported as a structural property, not corrected.
- **Audit figures not reconstructed here.** I could not tell how the audit defined "mean improvement +4.24 bp". Its stated cells imply R(60,360) − R(30,330) = +5.71 bp at whichever weighting it used. Both weightings, midpoint and touch, are reported so the figure can be reconciled.
- **Not run on real data or Windows.** The PowerShell script is unexecuted here (no PowerShell in this workspace) and avoids constructs newer than PowerShell 5.1. The real gate runs first on the founder's machine.
- **Descriptive only.** One session, 33 unique Policy B selections, and a result that depends on three events. Nothing here selects a delay, a threshold or a strategy.
