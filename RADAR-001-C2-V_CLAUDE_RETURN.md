# RADAR-001-C2-V | Claude independent targeted verification

Candidate: `codex/radar-001-c2` `d787f068d1061135cac3fe2b9243918dc8362822` (tree `6220ae117beca499f089c62d3f2766dcc0c7a511`), parent C1 handoff `5641e1cc1a1c21d7f67b2d20451e55acf4bbb47e`.
Reviewer: Claude (non-author of C2). Offline only. No broker access, no credentials, no orders, no recording.
Activation: NONE. Existing holds and historical evidence unchanged.

## Verdict: HOLD (one operational blocker, B1)

Every binding the dispatch asks about checks out, apart from one reconciliation defect. That defect can leave the account holding the asset after a successful non-BTC BUY, with SELL blocked. It goes directly against the founder's round-trip priority, so the verdict is HOLD rather than PASS.

## Independently executed (Claude, Linux)

| Check | Result |
|---|---|
| `radar001.test_terminal` + `radar001.test_adapter`, Python 3.12.x | 44/44 OK |
| Same, Python 3.13.18 | 44/44 OK |
| `paper_pair` identity probes | lowercase symbol refused; `ETH/USDT` refused; uppercase UUID refused; non-BTC without id refused; partial release (symbol only) refused; BTC with empty id allowed (legacy) |
| Reconciliation probe at the C2 pin (below) | BTC/USD BOUNDED, ETH/USD **BREACH** on the same fill |

Author-reported and not reproduced here: Windows execution, hosted execution, venue eligibility, fills.

## Targeted findings

**Selected-pair binding: PASS.** A single symbol and asset_id is threaded through: release record (`paper_pair.released`, both keys required, Step F and trip only), adopted policy (`adopted_policy` requires `(symbol, asset_id) == released(release)`), RADAR row (`Panel.check_release`: symbol, asset_id, maximum, risk, digest and terms), broker (`AlpacaPaperBroker` aliases, order acknowledgement, fills and positions all checked against asset_id), market (`LiveMarket(symbol=)`, quote and bar identity), sealed asset GET endpoint (`/v2/assets/<SYM>%2FUSD`, sealed target recomputed) and venue asset id (`normalize_asset` pins `flags["id"] = asset_id`; D11R checks `asset.id`/`symbol`). The send gate also re-checks the instrument (`_metadata_failures`). A BTC release cannot authorize another pair. Nothing is substituted automatically.

**Eligibility: PASS (offline).** Hosted screening requires a canonical lowercase UUID, `fractionable: true`, tradable, `limit_ioc`, account `eligible_symbols` and the full grid. Missing terms exclude the pair. Preflight requires zero positions for a non-BTC symbol (stricter than BTC). Snapshot fields are founder inputs. Step F GET re-binds them to venue truth before any order.

**Dollar-risk calculations: PASS with disclosed limits.** Quantity is fixed by the first-contact minimum and never resized. The budget sets only the informational stop and can exclude a pair. The target is 1.5× modeled net loss. Friction is 25 bp per side plus spread. Realized loss can exceed the budget (gap, IOC slippage, no protective order). That is disclosed.

**Fresh venue quotes: PASS.** The proposal limit and size come from a new Alpaca Paper quote, not the screening data. The monitor calls `fresh(q, clock)` and checks the quote symbol. FD-MKT-1 refuses a nonmarketable BUY with no repricing.

**Explicit entry confirmation: PASS.** The founder must type a per-proposal APPROVE token, and Enter declines. `max_entry_attempts=1`.

**Discretionary SELL: PASS.** S requests a SELL, which needs a fresh quote, sellable inventory, venue floors and a typed SELL token. One SELL per trip (`_intent_failures`, H5). Level crossings never submit anything.

**Fee denomination: PASS (logic).** The fee is in the base asset on BUY and in USD on SELL. The base is derived from the linked SEND_INTENT symbol. The legacy `btc` keys mean base units, as disclosed. The 25 bp estimate still has to be checked for the selected asset's tier.

**Paper isolation: PASS (unchanged).** Only the existing paper construction can place orders. Step F and smoke tests are GET-only. TradingView is visual only.

**Duplicate-order prevention: PASS.** Release consumption is one-use. Existing orders block submission. One entry attempt, one SELL intent, no blind cancel, no repeat submission of a partial exit.

## B1 (blocker): zero base-unit reporting tolerance for non-BTC pairs

`harness/sl_pt_001i/reality.py:58`

```python
VenueProfile(Fraction(1, 100), Fraction(1, 10**9) if pol.symbol=="BTC/USD" else ZERO, ...)
```

The PD-1/PD-2 hypothesis (base balances reported to 1e-9) is kept for BTC only. For every other pair the slack is zero. A smallest exitable quantity on a 1e-9 grid gives a 25 bp fee with up to 13 decimals. If the venue reports the post-fee quantity rounded at 9 decimals, `reconcile` returns BREACH. An undisposed BREACH blocks every further intent, SELL included (`p21_paper.py:359-362`). The account is then left holding the asset, and only a separate disposition can clear it.

Probe at the pin: q = 0.003343891, price $3,000, fee 8.3597275e-6 rounded up to 8.36e-6.

```
BTC/USD -> BOUNDED
ETH/USD -> BREACH
```

That BREACH is a correct fail-closed result for an unverified venue hypothesis. It is still an operational blocker for completing a round trip.

Shortest fix (needs founder adoption, Codex implements, Claude re-verifies, about one line plus one test):
- **FD-PD2X:** adopt the 1e-9 base-reporting step as a hypothesis for the selected USD crypto pair, the same status it has for BTC. Then set `btc_step = 1e-9` for any pair released under `paper_pair`, and add a test reproducing the probe above (BOUNDED for the selected pair, BREACH still raised at 2e-9 beyond the fee bound).

Alternatives: select BTC/USD through RADAR, which avoids B1 but is not multi-instrument, or accept the stranding risk with RT04-X-style disposition ready.

## Limits on continued holding (informational, not blockers)

- The SELL window ends at the release's `exit_deadline_utc`. After that the terminal prints "Exit window expired. Check residual immediately" and no SELL is possible under that release. The residual needs a separately authorized exit-only disposition (RT04-X precedent).
- The FD-TRIP handoff expires 300 s after issue. A partial SELL fill leaves residual exposure, and the SELL is not repeated.
- The stop and target are informational only. No protective or target orders exist, and nothing exits automatically.
- An undisposed BREACH also blocks a SELL (see B1).

## Operational blockers vs deferred research

Operational (must clear for the first multi-instrument round trip):
1. B1 fix and re-verification, or the founder chooses an alternative.
2. A current screening input: one fresh ORC recording (collector `codex/orc-002-c1` `9e2d654` is admissible, not yet authorized).
3. A normalized eligibility snapshot. No tool in the repo builds it from GETs, so the founder writes it by hand, as a hypothesis that Step F re-binds.
4. A read-only inventory and account check (flat, no open orders, cash = equity ≥ $2,700, multiplier 1, shorting disabled).
5. D11R release → digest adoption → GET-only Step F → one-use FD-TRIP, all bound to the same symbol and asset_id.

Deferred (no bearing on one round trip): predictive value of the score, validating the fee tier per asset, Windows test parity, P3/Track B, and the GPT standalone verifiers already open.

## Founder authorizations needed (in order)

1. **FD-PD2X** (B1 hypothesis extension) and a Codex correction to C2. Claude then re-verifies.
2. **One ORC screening recording** under ORC-002-C1 pre-run conditions.
3. **Read-only inventory and account check.**
4. **Pair selection**, then the D11R release for that pair, digest adoption, Step F release, and FD-TRIP release with entry and exit deadlines.

## PowerShell 5.1 (offline, safe now)

```powershell
cd C:\Users\gosur\Sentinel_EAR
git fetch origin
git checkout --detach d787f068d1061135cac3fe2b9243918dc8362822
git rev-parse HEAD
py -3.12 -m unittest -q radar001.test_terminal radar001.test_adapter
$out = Join-Path $env:TEMP ("RADAR_" + [guid]::NewGuid().ToString("N"))
py -3.12 -m radar001.terminal --out $out
Get-Content (Join-Path $out "session.jsonl") -Tail 6
```

Expected: HEAD `d787f068d1061135cac3fe2b9243918dc8362822`, `Ran 44 tests ... OK`, and the synthetic ETH/USD rehearsal ending flat or with the residual reported.
Stop if: the hash differs, any test fails, or any prompt asks for keys. No keys are needed offline.

No broker access, orders, recording, merges or changes to other branches were made here. Publishing this return is not an operational release.
