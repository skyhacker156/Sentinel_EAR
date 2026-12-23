# MARKET-15M-001-C | Data access readiness

Sentinel Labs / Subutai / MARKET-15M-001-C · Claude · 22 December 2026

**Verdict: READY for your authorization. No rebuild is needed.** The verified MARKET-014-A probe already covers SPY and
QQQ. Its pins match, and its 23 offline tests pass again. It has never been run, so free access to full-market history
is documented but **not yet proven on your account**.

- Primary: **SPY**. Comparison: **QQQ** (proposed). Exposure: **1×**, no leverage.
- Nothing here contacted Alpaca's data service, used a key or placed an order.
- MARKET-15M-001-A HOLD and HFX-001 STOP preserved. Activation NONE.

**Decide one thing before the run:** what a plain "403 forbidden" means (section 8). The probe cannot tell a mistyped
key from missing access, and the frozen rule stops on either.

## 1. Pins

| Item | Pin |
|---|---|
| **Candidate C2 (code to run)** | `61b10d1d01a858899d53551e76b10ea83c9e7da2` |
| Pin record | `f526a789427f09e4b6ad3acbc2610dfbb81c2e4c` (`claude/market-014-a-c2`) |
| **Independent verification: PASS** | `0d3f115176271af79682ab013760111dd8ea9067` (`codex/market-014-a-c2-v`) |
| `probe.py` | `cf6e9e23737f6ad982dd4adb1abdad67b9444c8e1f15b68b25f53829d7bcb53c` |
| `test_probe.py` | `669cce2b850f46c0d4ab1a32e6085f89fbde1cd9b75dd0f3b03164bd507dfa87` |
| `run_market014.ps1` | `fde09e775bc2fc0d84743db3ec37c346ef3289efe8da9ade41a88725ff834d7b` |

I recomputed all three hashes from the candidate commit. They match the pin record, the checksum file and the two
hashes inside the launcher. They also survive a checkout with Windows line-ending conversion turned on.

**Scope of the PASS:** Codex replayed the last two defects and carried the other controls forward by inspection. It
made the candidate eligible for a separately authorized local run and authorized nothing itself.
Do not use A (`0e130ae3`) or C1 (`efd50e92`): both were held.

## 2. Full market (SIP) or IEX only

| Need | Free Basic plan | Algo Trader Plus, $99 a month |
|---|---|---|
| History, all exchanges (SIP) | Yes, if the window ended **at least 15 minutes ago** | Yes, no delay |
| History, IEX only | Yes | Yes |
| Live, all exchanges | **No** | Yes |
| Live, IEX only (about 2.5% of volume) | Yes | Yes |

**Alpaca's own pages disagree.** Its FAQ states the 15-minute rule above. Its historical-data page calls IEX the only
feed usable without a subscription. The FAQ is the more specific of the two, and forum answers agree with it. The probe
settles the question for your account.

## 3. Paper-account keys

**They should suffice.** A forum answer says any key, paper or live, reaches the same market data. The documentation
makes the Basic plan the default for both account types. I found no page in the main documentation that says it
outright.

Your 17 December IEX archive (7,626,394 records) came from the same data service, using instructions that called for
paper-account keys. That suggests the keys work there. It says nothing about SIP access. If you have since reset the
paper account, the old keys are dead and need regenerating.

## 4. Ceilings

| Limit | Value |
|---|---|
| Requests | **44 at most**: 4 for bars, 40 for quotes. No retries |
| Pace | At least 0.4 s apart, so under 150 a minute. The free limit is 200 |
| Symbols and date | SPY and QQQ, Tuesday **15 December 2026** only |
| Bars | One-minute, 14:30 to 21:00 UTC (09:30 to 16:00 Eastern), 500 per page |
| Quotes | **One minute**, 17:00 to 17:01 UTC (12:00 to 12:01 Eastern), 10,000 per page |
| Early stop | A failure on bars prevents any quote request |
| Destination | `data.alpaca.markets`, read-only. Redirects refused. No order or account address |
| Download size | **No byte limit in the code.** The page limits imply about 48 MB at most (my estimate) |

I would not rebuild for the missing byte limit. The page limits bound it, and any code change would void the PASS.

## 5. Quotes and live streams

| Source | Status | Does the probe test it? |
|---|---|---|
| Historical SIP quotes and bars | Documented, free after 15 minutes | **Yes** |
| Live IEX stream, `v2/iex` | Free, 30 symbols | No |
| Live SIP stream, `v2/sip` | Paid plan | No |
| 15-minute delayed SIP stream, `v2/delayed_sip` | Exists. Whether it is free is not stated | No |
| Test stream, `v2/test`, symbol `FAKEPACA` | Works outside market hours | No |

Without a paid plan the usual limit is **one live connection**. A second is refused with error 406.

**What this means for a 15-minute study.** The free live quote is IEX's own bid and ask, not the best price across all
exchanges. A free design could decide on IEX quotes and score costs against SIP history afterwards. That works only if
the probe passes.

## 6. Windows PowerShell 5.1

**Compatible by inspection, still untested on Windows.** The launcher parses without errors, uses no newer-PowerShell
operators and contains only plain ASCII. I have no Windows machine, and Codex recorded the same gap.

- Use the ordinary PowerShell window, **not the ISE**, and do not redirect its output.
- `python --version` must show 3.10 or later. The launcher calls `python`, not `py`.
- If Ctrl+V does not paste into the hidden key prompt, right-click instead.

## 7. Account rules and costs at 1×

From Alpaca's pages. **I cannot see your account.**

- **Day-trade count:** the $25,000 rule and the four-trades-in-five-days limit are gone.
- **1× is not automatic.** With $2,000 or more, an account can receive up to 4× intraday buying power. The account
  setting `max_margin_multiplier` accepts "1", and another setting turns off shorting. Changing either is yours to
  authorize. It is not needed for the probe.
- **Check it took effect.** One forum report shows a paper account whose setting and actual multiplier disagreed.
- **Below $2,000:** no margin and no shorting.
- **Unresolved:** whether same-day sale proceeds can be reused at a 1× setting. At $3,000 one position uses nearly all
  the cash, so this decides whether a second trade the same day is possible.

| Round trip, 4 shares | SPY at $731.48 | QQQ at $677.99 |
|---|---|---|
| Position | $2,925.92 | $2,711.96 |
| Commission | $0 | $0 |
| Regulatory fees, each rounded up to a cent | $0.10 | $0.09 |
| Spread, one to two cents a share | $0.04 to $0.08 | $0.04 to $0.08 |
| **Total** | **$0.14 to $0.18 (0.48 to 0.62 bp)** | **$0.13 to $0.17 (0.48 to 0.63 bp)** |

- Published 30-day median spread: SPY 0.00%, QQQ 0.00% (Fidelity shows 0.01% for QQQ). **On cost the two are level.**
- These totals exclude slippage. MARKET-EDGE-001-C1 assumes 2 bp for SPY, which is the safer planning figure.
- FINRA filed to pause its share of the fee for October to December. Whether or not it applies, it is one cent.
- Paper fills ignore market impact, latency slippage and queue position, so paper results will flatter any strategy.

## 8. Founder-local commands

**Do not run either block until you have authorized it.** Use one ordinary PowerShell window for both.

**Block A: prepare and check.** Contacts GitHub only. No keys, no Alpaca.

```powershell
$root = "$env:USERPROFILE\SentinelRuns"
$src  = "$root\market014c2_src"
New-Item -ItemType Directory -Force $root | Out-Null
git clone https://github.com/skyhacker156/Sentinel_EAR.git $src
git -C $src checkout --detach 61b10d1d01a858899d53551e76b10ea83c9e7da2
cd "$src\market014"
$want = @{
  'probe.py'          = 'cf6e9e23737f6ad982dd4adb1abdad67b9444c8e1f15b68b25f53829d7bcb53c'
  'test_probe.py'     = '669cce2b850f46c0d4ab1a32e6085f89fbde1cd9b75dd0f3b03164bd507dfa87'
  'run_market014.ps1' = 'fde09e775bc2fc0d84743db3ec37c346ef3289efe8da9ade41a88725ff834d7b'
}
$bad = 0
foreach ($f in $want.Keys) { $h = (Get-FileHash -Algorithm SHA256 "$src\market014\$f").Hash; if ("$h" -ne $want[$f]) { $bad++; "MISMATCH: $f" } }
$ok = ($bad -eq 0)
if ($ok) { 'PINS MATCH' } else { 'STOP: pins do not match' }
python --version
if ($ok) { python -I .\test_probe.py }
```

Expect `PINS MATCH`, then `Ran 23 tests` and `OK`. Two `REFUSED:` lines may also appear. They come from the tests and
are normal.

**Block B: the one live run.** It asks for the key ID and secret, hidden, and clears them when it ends.

```powershell
if ($ok) { powershell -ExecutionPolicy Bypass -File .\run_market014.ps1; "exit code: $LASTEXITCODE" } else { 'STOP: pins not verified in this window' }
```

**Why these differ from the original instructions.** Pasted as one block, the originals would launch even after a hash
mismatch, because a comment cannot stop anything. Block B refuses unless Block A passed in the same window. The probe
and its launcher are unchanged. I tested both blocks in PowerShell 7 on Linux with the launch replaced by a stub: a
clean copy proceeds, and an altered or missing file is refused.

**Share back only** `SANITIZED_SUMMARY.json` and `SANITIZED_SUMMARY.sha256`. The `raw\` folder holds prices. Never
commit or send it.

### Reading the result

- Exit code 0 means the run **completed**. The seven verdicts decide.
- **All PASS:** free SIP history works for these two symbols. It does not authorize a study, a larger download or a trade.
- **Anything else:** the frozen rule says STOP. No paid plan, no IEX substitute, no rerun on a disappointing result.

**The gap.** Alpaca returns 403 for a wrong key as well as for missing access. The probe records `FORBIDDEN` for a
general 403 and `FORBIDDEN_RECENT_SIP` when the message names the subscription.

**Proposed, not adopted:** a plain `FORBIDDEN` or `UNAUTHORIZED` on the first request counts as unresolved. You read the
message in `raw\bars_p001.json` locally. If it shows bad credentials, one rerun is allowed. Everything else stays STOP.

## Founder decisions

1. **Authorize the run?** I recommend yes: it is free, single-use and limited to 44 requests. Suggested wording:
   "Authorize one founder-local run of MARKET-014-A-C2 at `61b10d1d`, Blocks A and B, 44-request ceiling."
2. **Adopt the 403 rule above,** or keep the strict STOP.

## Not established

- SIP access, key validity and PowerShell 5.1 behaviour on your machine.
- Any live stream, including whether the delayed one is free.
- Any predictive signal. This return covers access and cost only.

## Sources (read 22 December 2026)

- Alpaca documentation: [plans](https://docs.alpaca.markets/docs/about-market-data-api),
  [market data FAQ](https://docs.alpaca.markets/docs/market-data-faq),
  [historical stock data](https://docs.alpaca.markets/docs/historical-stock-data-1),
  [stock streams](https://docs.alpaca.markets/docs/real-time-stock-pricing-data),
  [stream errors and test stream](https://docs.alpaca.markets/docs/streaming-market-data),
  [paper trading](https://docs.alpaca.markets/docs/paper-trading),
  [intraday margin rule](https://docs.alpaca.markets/us/docs/understanding-the-new-intraday-margin-rule),
  [margin and short selling](https://docs.alpaca.markets/docs/margin-and-short-selling),
  [account settings](https://docs.alpaca.markets/reference/patchaccountconfig-1)
- Alpaca forum (secondary): [paper or live keys](https://forum.alpaca.markets/t/paper-trading-options-pricing/17795),
  [free SIP history](https://forum.alpaca.markets/t/cant-read-spy-minutes/14293),
  [multiplier mismatch](https://forum.alpaca.markets/t/paper-trading-buying-power-no-longer-including-margin/19389)
- Funds: [QQQ, Invesco](https://www.invesco.com/us/en/financial-products/etfs/invesco-qqq-trust-series-1.html),
  [QQQ, Fidelity](https://digital.fidelity.com/prgw/digital/research/quote/dashboard/summary?symbol=QQQ).
  SPY and fee sources are listed in MARKET-15M-001-B (`d07a69ab`).
