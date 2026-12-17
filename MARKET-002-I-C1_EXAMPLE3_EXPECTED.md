# MARKET-002-I-C1 — Example 3 expected arithmetic (written before execution)

Sentinel Labs / Subutai / MARKET-002-I-C1 · 17 December 2026 · Pre-registered expectations for the B4 fixture. This document was committed before the fixture was run. Synthetic only. Activation NONE.

## Purpose

A deterministic fixture in which **REVERSE selects a different instrument from REMOVE and RETAIN.** The observer formulas, budgets and cooldowns are unchanged.

## Symbols

Every symbol has a quote every second from 09:30:00. Trade prices are constant. Each midpoint path is m0 to 10:01:00, then m1 = m0(1 + d1/1e4) to 10:04:00, then m2 = m1(1 + d2/1e4).

| Symbol | Construction | S_A | Δρ | REMOVE | RETAIN | REVERSE |
|---|---|---|---|---|---|---|
| H1–H4 | As in Examples 1–2 | 30, 29, 28, 27 | 0 | same | same | same |
| F1 | Filler | −0.3065 | 0 | — | — | — |
| P | W-like: d1 = d2 = 7.9968 bp (\|m5\| 16), spread 2, n5 50, Bn 25; base 200 sh every 12 s (Q60 1,000); 13 + 12 extras of 200 equalize W1 and W2 at p; $40 | **15.0986** | **0** | 15.0986 | 15.0986 | 15.0986 |
| Q | U mirrored: **d1 = 12, d2 = 3** bp (\|m5\| 15.0036), spread 2, n5 60, Bn 30; base 200 every 10 s (Q60 1,200); 15 + 15 extras of 200; $50, so V1 = V2 = $300k | **14.1022** | **ln(0.011/0.041) = −1.3157** | 14.1022 | 12.7865 | **15.4179** |

**Expected selections at p = 10:05:14**, all held for the 15 samples 10:05:00–10:05:14:

| Arm | Top 5 | Fifth slot |
|---|---|---|
| REMOVE | H1–H4 + P | P: 15.0986 > 14.1022 |
| RETAIN | H1–H4 + P | P: 15.0986 > 12.7865 |
| **REVERSE** | H1–H4 + **Q** | **Q: 15.4179 > 15.0986** |

**Placebo:** F1 for every alert at p. F1 is the only eligible symbol not alerted.

## Post-alert paths (MARKET-002 outcomes)

**P:** midpoint flat after 10:04, base trades only.

**Q:**

- The midpoint steps to **m2 × 0.998 at 10:08:00** (−20 bp).
- Extras: 10:05:25 900; 10:05:38 500; 10:05:50 1,000; 10:06:30 2,400; 10:07:30 600; **10:10:20 8,000**.

## Expected outcomes at ℓ = 30 s (t₁ = 10:05:44, t₂ = 10:10:44; written at 10:11:44)

**REVERSE → Q.**

| Quantity | Expected |
|---|---|
| M | **20.0000** |
| Signed | **−20.0000** |
| SA | **1**: volume (t₁, t₂] = base 6,000 + 1,000 + 2,400 + 600 + 8,000 = **18,000** ≥ 15 × 1,200 = 18,000; final 60 s = 1,200 + 8,000 = **9,200** ≥ 3,600, with trades present |

O2, with touch = 1e4·(0.998·0.9999/1.0001 − 1) = **−21.9958**:

| Fee per side | Midpoint | Touch |
|---|---|---|
| 0 ¢ | −20.0000 | −21.9958 |
| 1 ¢ | −33.3333 | −35.3291 |
| 2 ¢ | −46.6667 | −48.6625 |

**REMOVE and RETAIN → P:** M = **0.0000**; SA = **0** (base volume 5,000 < 15,000).

## Expected outcomes at ℓ = 60 s (t₁ = 10:06:14, t₂ = 10:11:14; written at 10:12:14)

**REVERSE → Q:**

- M = **20.0000**.
- SA = **0**: volume (t₁, t₂] = 6,000 + 2,400 + 600 + 8,000 = **17,000** < 18,000. The 10:05:50 trade now falls before t₁.

**P:** M = 0; SA = 0.

## Expected session statistics (ℓ = 30, primary; H1–H4 concordant with M = 0)

| Arm pair | Classification | M | SA |
|---|---|---|---|
| REVERSE − REMOVE | Concordant H1–H4; exclusive Q vs P | D_s = mean(0, 0, 0, 0, 20) − mean(0 × 5) = **4.0** | D_s = 1/5 − 0 = **0.2** |
| RETAIN − REMOVE | All concordant | D_s = **0.0** | D_s = **0.0** |

**At ℓ = 60:** REVERSE − REMOVE gives D_s(M) = **4.0** and D_s(SA) = **0.0.**

**Scope:** only the five alerts at 10:05:14 per arm are compared. Later alerts are pending at the fixture end and excluded.
