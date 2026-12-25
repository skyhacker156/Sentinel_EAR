# MARKET-COUNTERPOSITION-001-D | Design-delta verification packet

**For:** Codex, independent verifier. **Send on 26 December 2026, not before.** **Scope:** the C-to-D design delta only. Documentary. No code
change, data, market request, simulation or holdout access.

## Pins

| Object | Commit or SHA-256 |
|---|---|
| Version C, unmodified | `ed4205912b1648d210592dfec0148f30b6018beb`, folder `g2-selection-001-c/` |
| Version C design PASS | `9d2ec441aa336d049d0cd1549dc4dabd6eb0c958` |
| ENG-001-A | `0c70eeabec9c86b2f0daf6f75bae841bdc8bd048`, protocol `b5a89061cd08f54d9afb0df651ee33c43c622096f2de86084a1817a75a0d400f` |
| Verified code and its PASS, both for C | `682bc4b17c46a7968530b82c29240b43174fe6ba`, `7a19b3ff6b608603c3618420252ceb88d7bf7935` |
| `2_PROPOSITION.md` | `76dbe7f757c3dfca192be56718328c208faadfa1d52e86a3dc30d4c17e206445` |
| `3_PROTOCOL.md` | `bc3c7199a9fceab848f735f3bfd77df76340c89c75b715380c04c5477341d1df` |
| `4_DATA_REQUIREMENTS.md` | `85f48aa93db6cdd5be04a449d1e81df03bcdba6379fea857d65816d7205a2407` |
| `5_STOPPING_CRITERIA.md` | `79b8bbaa8cdda6d7415361cadfc37caad9d251999fb529f03c8e8a0c91367ecb` |
| `C_TO_D.diff` | `e1e01f666e58cb55534d877a6fb94cc7a4cbaf1e9528e9fb041c79a351f202cf` |

## Commands, from the repository root

```
(cd counterposition-001-d && sha256sum -c SHA256SUMS)
for f in 2_PROPOSITION 3_PROTOCOL 4_DATA_REQUIREMENTS 5_STOPPING_CRITERIA; do
  diff -u --label C/$f.md --label D/$f.md g2-selection-001-c/$f.md counterposition-001-d/$f.md; done | cmp - counterposition-001-d/C_TO_D.diff
head -2246 counterposition-001-e1-c2/data/SESSIONS.txt | sha256sum      # expect 7b3b18a8...2c76
```

## Questions. Answer each PASS, HOLD or FAIL

1. **Exact delta.** Is `C_TO_D.diff` the whole difference, and does the ledger describe every hunk?
2. **Preservation.** Are the proposition, scan, returns, statistics, thresholds, costs and decision rows unchanged?
3. **Calendar.** Are 2,246 sessions, the list hash, the split after 1 July 2020 and 108 intervals correct?
4. **Ceiling.** Is 324 right, and enough for any month in the sample?
5. **Adequacy.** Are the scaled planning figures right, and is it sound to keep the floors as they are?
6. **Seal.** Do the end date and constraint 7 keep every request clear of the holdout, including the final one ending at 04:59 UTC on
   1 January 2025? Does the record state the 2024 permission no wider than the founder gave it?
7. **Missed consequences.** Does any other rule, number or reference in the frozen text depend on the old end date?
8. **Carry-forward.** Are the earlier findings carried over correctly, including E0 for Version D?

## Points to challenge

- **The last month's edge.** The request window runs to 23:59 New York time, so it takes in 31 December's after-hours bars. They are
  discarded, as in Version C.
- **Absolute slack is smaller.** The 98% test now allows 44 unusable sessions instead of 54. The percentage is unchanged.
- **The holdout stays unopened, not unknown.** SPY's public price history for 2025 and 2026 is common knowledge.
- **I recommended this route,** and I also wrote ENG-001-A and Version C.

## Return format

One verdict, the eight answers, any required corrections and checksums. A PASS makes the code change eligible for a separate founder
dispatch. It authorizes nothing by itself.
