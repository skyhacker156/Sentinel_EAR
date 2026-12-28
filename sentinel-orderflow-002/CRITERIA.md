# SENTINEL-ORDERFLOW-002 | Criteria, fixed before fresh data was viewed

Claude, 27 December 2026. Judgment-based numbers, not tested or optimized.

**Data:** Coinbase public trades. Buying (B) and selling (S) are dollars from the side that crossed the spread. Imbalance I = (B - S) / (B + S).
Price change runs from the first to the last trade in the window.

| Signal | Window | Flow | Price response | Points |
|---|---|---|---|---|
| 1. Selling absorption | last 3 minutes | I of -0.30 or lower | change of -3 bp or better, and last trade at least 5 bp above the window low | +1 |
| 2. Buying confirmation | last 60 seconds | I of +0.30 or higher | up 3 bp or more | +1 |
| 3. Buying exhaustion | last 3 minutes | I of +0.30 or higher | up less than 3 bp | -2 |

**Minimum activity:** $50,000 and 50 trades in 3 minutes; for signal 2 also $20,000 in the last 60 seconds. Below that, "not measurable", 0 points.

**Eligible:** Binance.US USD pair, also on Coinbase, with a round-trip cost of 10 bp or less on $3,000.

**Ranking:** points, then lower cost, then stronger 15-minute price change. If nothing scores +1, the top pick is labeled "no signal".
