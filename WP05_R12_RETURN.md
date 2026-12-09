# WP05-R12 return — $2,700 entry equity floor

Dispatch: hub `efc119858cff397e4fa24e86eefb78f34f65ca35`. Author evidence only; **WP-05 stays HOLD until Codex accepts this pin.**

| | |
|---|---|
| Parent | `547fe3394df21fb812af53ad06461b14af7726aa` (tree `424f71245cbaa291963fed258e75f3feef74d72c`) |
| **Candidate** | **`9fdf81d60566540a2fcf6bc6cc47d0adfdead9bb`** |
| **Tree** | **`dc76d992afd75c1f089abe3d1be993c77283b9b2`** |
| Branch | `claude/wp05-r12` (this file and the status note are later, documents only) |

## Change (4 source files, +9/−4; one new test file)

| File | Change | Blob | SHA-256 |
|---|---|---|---|
| `harness/sl_pt_001i/p21.py` | `freeze` sets the R12 gate to max($2,700, 90% of equity) | `e65519976127345fb4403181553eb9e4715c4764` | `b874fd8a176b653f5dd4b6c3a182b2cde5f354609f7d015ef66deb6111ad4cdd` |
| `harness/sl_pt_001i/p21_paper.py` | `adopted_policy` refuses a gate under $2,700 even when the digest is valid | `bcab8dbcc3b5acb912248d1cd5f4792c6a51d7cc` | `a079a4211127abd4fa50ecf2e91d7ba13308b93a5a74df46eaa9f0ef84a62732` |
| `harness/sl_pt_001i/p21_evidence.py` | fixture audit recomputes the same maximum | `616023ef164d0b3ae9327f7a676271188083fb28` | `85116680aff7d52d7e309c2d9e5ffc34428bf4cccbe8d36dfd975a2196404a44` |
| `harness/sl_pt_001i/p21_stage_d.py` | Stage D fixture verifier recomputes the same maximum | `bbed998ce3ea81b0db82c63dca01f2116d9300e8` | `bd6ab9adfb2d5544f4914aade3dfee8afbb77f96c762e60ab42c13905638cd30` |
| `bedrock/test_wp05_r12.py` | new, 11 tests | `7491f397fa54f83c43b7ef209225d4237cc1bf3f` | `6702d10d6b6df43d2a63184b3176f09d952b26ea7b01d69877cd878990d36349` |

D11R, Step F and renewal already rebuild the policy through `freeze`, so they follow without edits. The BUY rule is unchanged and reads the corrected field. The generic legacy `freeze_policy_from_account` is untouched.

## Controls (synthetic, sockets refused)

| Required | Test |
|---|---|
| Below / at / above $2,700 | `test_threshold`, `test_d11r`, `test_send_rule_boundary` ($2,699.99 refused; $2,700 and $2,700.01 pass) |
| Re-adoption after loss | `test_after_loss_below`, `test_after_loss_at_and_above`: gate stays $2,700, below it no session, approval or POST |
| Valid digest, below floor | `test_adoption_boundary`, `test_below_floor_refused_before_any_effect`: `trip`, `stepf` and `dispose` through the CLI; release unconsumed, journal and requests unchanged; $2,700 control passes this check |
| Stricter gate kept | `test_threshold`, `test_stricter_kept` ($3,500 equity → $3,150) |
| Consistent reproduction | `test_verifiers_reproduce`, `test_renewal_reproduces`, `test_below_floor_policy_object_cannot_renew` |
| SELL unaffected | `test_after_loss_at_and_above` sells with account cash under $2,700; `test_send_rule_boundary` |
| R17/R19/R20 | existing `test_mva001` D4 and C2 tests; R20 also blocks first inside the loss tests |

Run on Python 3.12: `test_wp05_r12` 11, `test_mva001` 39, `test_p21_paper` 31, `test_ofc103_p21` 24, `test_ofc112_f3` 8, `test_rt04x` 41 — all OK. On the parent's source, 8 of the 11 new tests fail; the other 3 are controls of unchanged behavior. Eight one-line mutants of the change and the BUY comparison: all caught.

**Not run:** `ofc138/test_b_gated_d11r.py` did not import here (`fixtures.make_pki` not found on this test path), so the D11R change is tested only at `operative_p21`. No broad regression.

## Limits, for the verifier and founder

1. **"Stricter gate" reading.** It means 90% of currently verified equity when that exceeds $2,700. There is no memory of higher past gates: equity $3,500 → $3,200 lowers the gate from $3,150 to $2,880, as before. "Never lower that floor" was read as the $2,700 floor. A ratchet would be a separate decision.
2. **Below $2,700, new D11R reports fail**, so no new Step F or disposition can be based on one until equity recovers. This fails closed; `dispose` sends no orders, but an unresolved breach there would need founder disposition.
3. **Older adopted reports with equity under $3,000 are now refused,** including by the spent RT04-X command. Renewals from such reports no longer reproduce under this candidate; verify those under their own pins.
4. The check is at adoption and Step F, not in the policy class, to leave legacy fixtures alone.

R12 alone establishes no other policy conformity.

## Codex handoff

Verify exactly `9fdf81d` against `547fe33`. From `harness/`:

```
E=$(realpath ../experiments/sl-pt-001/state_collector/EAR-0025)
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.:tests_i:../bedrock:$E/ofc164:$E/ofc199:$E/ofc218:$E/ofc237:$E/rt04x:$E/ofc240
python3.12 -m unittest test_wp05_r12 test_mva001
```

Most useful attacks: any route to a BUY with a gate under $2,700 that skips `adopted_policy` and Step F; and limit 1's reading.

No venue access, orders, release or deployment. Operational activation NONE. Track A HOLD. RT05 unauthorized.
