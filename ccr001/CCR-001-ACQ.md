# CCR-001 | G2 acquisition authorization and founder-local run

**Authorization (founder, chat, 2026-12-13 18:22 ET: "i authorize it"), recorded as G2.**
- **Data:** public Coinbase Exchange BTC-USD 900 s candles, candle start in [2016-12-01T00:00Z, 2026-01-02T01:00Z).
- **Volume:** 1,063 requests, 318,628 slots.
- **Protocol:** CCR-001-B-C1 @ 9008c4c805fe1adc2781be7ffb139ffd07109c05 (SHA-256 014c0cdf…35cc3b).
- **Gate status:** G1 narrow research exception accepted earlier. The HFX-001 economic STOP is preserved.

**Not authorized by this:**
- the analysis implementation (G3);
- opening prices, returns or events;
- any change to the protocol;
- redistribution of raw candles.

**Why founder-local:** this session's network refuses `api.exchange.coinbase.com` (proxy 403). The raw data stays on the founder's machine, like OP01. Only the manifest, summary and seal are published.

## Commands (Windows PowerShell 5.1)
```powershell
cd C:\Users\gosur\Sentinel_EAR
git fetch origin claude/ccr-001-acq
git checkout claude/ccr-001-acq
py -3 ccr001\test_acquire.py
py -3 ccr001\acquire.py --out "C:\SentinelData\CCR001-candles"
echo "exit=$LASTEXITCODE"
```
- **Self-test:** expect `PASS 6/6 (offline; fake responses, no market data)`.
- **Run time:** about 10–15 minutes, with progress printed every 50 requests.
- **Output folder:** must not already exist, and must be outside the repository.
- **Exit codes:**
  - **0:** complete, no integrity flags.
  - **2:** a flag was raised:
    - `INCOMPLETE_ACQUISITION`: a request failed after 5 tries, and the run stopped.
    - `DUPLICATE_DIFFERING_STOP`: the protocol §3 duplicate STOP.
    - `COVERAGE_OVER_1PCT_STOP`: the protocol §3 coverage STOP.

    Report the flag. Do not rerun into the same folder.

## Return (derived files only, never `raw\`)
```powershell
$d = "C:\SentinelData\CCR001-candles"
New-Item -ItemType Directory -Force ccr001\acquisition | Out-Null
Copy-Item "$d\manifest.csv","$d\summary.json","$d\SEAL.sha256" ccr001\acquisition\
git add ccr001\acquisition
git commit -m "CCR-001: founder-local acquisition manifest, summary and seal (no raw data)"
git push origin claude/ccr-001-acq
```

## What the script reads
- **Reads:** candle start times (field 0), for coverage and duplicate checks only. Whole candle records are compared only for equality between duplicates.
- **Does not read or compute:** prices, returns, σ, events or outcomes. Those come only after G3: an implementation of CCR-001-B-C1, independently verified, then run against these sealed bytes.
