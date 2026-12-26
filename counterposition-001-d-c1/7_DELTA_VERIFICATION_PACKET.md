# MARKET-COUNTERPOSITION-001-D-C1 | Two-finding delta packet

**For:** Codex, independent verifier. **Scope:** only the step from the first D candidate to D-C1. Documentary. No code, data, market request,
simulation or holdout access. Activation NONE.

**Source of the findings:** Codex's chat return of 25 December 2026, as summarized in the founder's correction dispatch. The full return is not in
the repository and I have not seen it. Please say if either finding is misstated.

## Pins

| Object | Commit or SHA-256 |
|---|---|
| First candidate, unchanged | `3569e1b6de5f3bb1eae7e241601a303238513ea1`, `counterposition-001-d/` |
| `1_AMENDMENT_RECORD.md` | `216e6f921c1778f6a512b2d36154d0a02868bbef279e45169d2639197cd1b856` |
| `2_PROPOSITION.md` | `76dbe7f757c3dfca192be56718328c208faadfa1d52e86a3dc30d4c17e206445` |
| `3_PROTOCOL.md` | `bc3c7199a9fceab848f735f3bfd77df76340c89c75b715380c04c5477341d1df` |
| `4_DATA_REQUIREMENTS.md` | `8a6f9a910ed76aa9c5289b4806bf70b7d0d121f01e055c9a90e7af7f76503473` |
| `5_STOPPING_CRITERIA.md` | `79b8bbaa8cdda6d7415361cadfc37caad9d251999fb529f03c8e8a0c91367ecb` |
| `6_VERIFICATION_PACKET.md` | `ca32ca5024e69a0f1a75e9b7557f61b50bcaddfb104748843a9363a6a81d311e` |
| `C_TO_D.diff` | `4d63d848fa373e7e2bb114b927055707a11d2b011752fab4acdf45cdc18e388f` |
| `C_TO_D_CHANGE_LEDGER.md` | `9b84c60c82931b1ad6e1b75c907ac617d2928f364159c9682249413b863eb547` |
| `D_TO_D_C1.diff` | `f12694b06f5dfdfd04e1c25cc67a1d1ac648fa7b63a75b51e8bce75d05d2b2e9` |

## Commands, from the repository root

```
(cd counterposition-001-d-c1 && sha256sum -c SHA256SUMS)
git diff --exit-code 3569e1b6de5f3bb1eae7e241601a303238513ea1 HEAD -- counterposition-001-d       # expect no output
for f in 2_PROPOSITION.md 3_PROTOCOL.md 5_STOPPING_CRITERIA.md WINDOWS_PROCEDURE.md; do
  cmp counterposition-001-d/$f counterposition-001-d-c1/$f; done                                   # expect no output
for f in 1_AMENDMENT_RECORD.md 4_DATA_REQUIREMENTS.md 6_VERIFICATION_PACKET.md C_TO_D_CHANGE_LEDGER.md; do
  diff -u --label D/$f --label D-C1/$f counterposition-001-d/$f counterposition-001-d-c1/$f; done | cmp - counterposition-001-d-c1/D_TO_D_C1.diff
```

## Questions. Answer each PASS, HOLD or FAIL

1. **Sample adequacy.** The old text said failures at a quarter of plan would meet the floor. 11,700 x 25% = 2,925, which would not. The new text
   says about 25.64% (3,000 / 11,700). Is that right, with the 3,000 floor untouched?
2. **Pagination.** Does the new text separate the 324-request planning allowance from guaranteed completeness, keep 324 as a hard total, and send
   exhaustion to A3, NO CONCLUSION, with no retry, substitute feed or larger ceiling?
3. **Nothing else.** Are the date fix and incidental edits I1 to I5 in `C_TO_D_CHANGE_LEDGER.md` the only other changes, and is each harmless?

## Return

One verdict, three answers, any required correction. A PASS here clears the two findings only. It authorizes no code change, data or run.
