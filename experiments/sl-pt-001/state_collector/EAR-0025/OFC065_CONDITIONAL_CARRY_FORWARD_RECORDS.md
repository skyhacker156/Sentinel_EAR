# OFC-065 — Conditional carry-forward records for a bounded P2 correction (Claude)

**READY FOR FOUNDER BOUNDED ENGINEERING AUTHORIZATION** (Claude's part). Nothing here adopts P2 or releases anything. `<P2>` / `<P2_TREE>` are filled only from a Codex-published, GPT-verified candidate. Activation NONE. The Run 07 evidence under `feed272` is preserved (OFC-064 §5).

## 1. Mechanical gates (executable, not judgment)

### 1a. Diff-scope gate: the precondition for every "carries" claim

P2 must be a descendant of `feed272` whose changes are confined to the first-contact hold path and its tests. Run this offline in the founder clone after the P2 worktree exists.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $P2 = '<P2>'
    if ($P2 -cnotmatch '^[0-9a-f]{40}$') { throw 'STOP: P2 not filled.' }
    git -C $Run06Clone fetch origin
    git -C $Run06Clone merge-base --is-ancestor feed27281feeb524b082d7e1fba2af626c9a34d3 $P2
    if ($LASTEXITCODE -ne 0) { throw 'STOP: P2 does not descend from feed272.' }
    $Changed = @(git -C $Run06Clone diff --name-only feed27281feeb524b082d7e1fba2af626c9a34d3 $P2)
    $Bad = @($Changed | Where-Object { $_ -cne 'harness/sl_pt_001i/operational.py' -and $_ -notlike 'harness/tests_i/*' -and $_ -notlike 'experiments/sl-pt-001/state_collector/*' })
    $Changed | ForEach-Object { "changed: $_" }
    if ($Bad.Count -ne 0) { throw "STOP: changes outside the bounded scope: $($Bad -join ', ')" }
    if (@($Changed | Where-Object { $_ -like 'experiments/sl-pt-001/state_collector/EAR-0025/ofc018_run03_evidence.py' }).Count -ne 0) { throw 'STOP: evidence tool changed.' }
    'P2 DIFF SCOPE PASS: only operational.py, tests_i and state-collector documents changed'
}
```

If this passes, `preflight.py`, `lifecycle.py` (Policy, sizing, R21, R4, `execute`), `mode_a.py`, `terminal.py`, `live_market.py`, `binding.py` and the evidence tool are byte-identical to the verified `feed272`. The digest-bearing `Policy` is therefore untouched.

### 1b. Stage D-lite gate: used only with a fresh D11R (pathway B)

The checker is [`ofc065_stage_d_lite_check.py`](ofc065_stage_d_lite_check.py), standard library only. It requires the reference export to be exactly `e07c242`'s (`e84e9e8c…`). It checks the new export's manifest, kind, source and flat/manifest flags. It requires `policy_fields` to be **byte-identical**, the digest to equal `6e7a6204…` (recomputed from the fields as well as read), and the asset metadata to be identical.

Claude self-test:
- same fields with a new observation, quote and sizing → **MATCH**, exit 0;
- `frozen_from` equity changed by $0.50 → **DIFFERS** `['frozen_from']`, exit 1;
- manifest mismatch → **DIFFERS**, exit 1.

**Any equity drift, even cents, changes `frozen_from` and the R7/R8/R12/R20 values. That forces full Stage D.** On MATCH, the Codex and GPT reconstructions at `f0055da` apply unchanged; GPT confirms.

## 2. Founder record drafts (unsigned; conditional)

**R-1 — 20 bp re-affirmation for P2**
> I re-affirm the OFC-045 selection of 20 bp proposal-to-send bid headroom, with the separate 1% modeled EXIT stress unchanged, for implementation `<P2>` (tree `<P2_TREE>`), profile OFC-014-B. It is a modeled engineering input. No adoption, connectivity or order authority.

**R-2 — D11R carry-forward decision (pathway A only; all conditions required)**
> Conditional on `P2 DIFF SCOPE PASS` and on GPT's exact-pin verification of `<P2>`, I carry forward the Run 06 D11R report (SHA-256 `8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842`, observed 2026-12-04T01:04:33Z) to implementation `<P2>`. The report-producing code (`preflight.py`, Policy derivation, evidence tool) is byte-identical to `feed272`. The carry-forward is valid only for UTC day 2026-12-04, with every fresh feasibility check before 23:00 UTC. No connectivity or order authority.

*Pathway B instead:* a fresh **D11R release** (OFC-045 text with `<P2>`), then the **Stage D disclosure authorization** (OFC-047 text with the new report SHA), then **1b**.

**R-3 — D2R-07′**
> I adopt policy digest `6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b` for Run 07 at implementation `<P2>` (tree `<P2_TREE>`). It is bound to D11R report `<REPORT_SHA>` observed `<OBSERVED_UTC>`, with Stage D by [reconstruction `f0055da` (pathway A) | Stage D-lite MATCH of export `<TIER2_SHA>` at `<COMMIT>` against `e07c242` (pathway B)]. Valid for that report's UTC day; fresh feasibility before 23:00 UTC. No order or release authority.

**R-4..R-7 — D15R-07′, Step F-07′, D13-07′, pre-START-07′**
These are the OFC-060, OFC-061, OFC-062 §3 and OFC-062 §4 texts, with `feed272` replaced by `<P2>` and the report SHA filled. D13-07′ **drops** the OFC-062 BUY-approval timing rule, which OFC-063 withdrew, and **keeps** the launch-guard clause.

## 3. Procedure deltas under P2 (prepared; applied only after adoption)

- **Setup:** the OFC-044 §3a block with `$Run06Pin`/`$Run06Tree` set to P2 and the worktree path `Sentinel_EAR_run07`. The offline suites must show the P2 counts reported by Codex and GPT.
- **D15R-07′ / Step F-07′:** the OFC-058 §4a/§4b blocks, with the D11R SHA updated under pathway B. **Required change to §4a's prefix guard:** as written, it expects the newest `mode_a` folder to be the Run 06 run folder. Under P2 the newest is the `feed272` D15R-07 smoke `mode_a_smoke_2026-12-04T015341Z_47ae11`, so the re-issued §4a must expect that exact name. The `$Run06Folder` derivation (the single `mode_a_run_2026-12-04*`) is unchanged. The new D15R-07′ smoke then becomes the closure verifier's prefix. The verifier needs only the newest pre-run snapshot to be a post-Run-06 smoke under the same digest, so the intervening `015341Z` smoke is harmless.
- **Run 07 execution:** the OFC-058 §4c launch block plus the OFC-062 §5 exact-prefix line, naming the new D15R-07′ smoke. The BUY aligned launch is unchanged.
- **Operator:** BUY at about :15 with about 40 s to inspect; EXIT at about :05 with about 50 s, the hold being 120–180 s. Unhurried; no timing rule on either approval.
- **Closure:** the OFC-062 §6 block, unchanged (the verifier is pinned). Before Run 07, rerun the verifier self-test on P2: `py -3.12 -I -B ofc041_run06_closure_verifier_selftest.py <P2 worktree>\harness`. Expect 11/11.

## 4. Acceptance criteria Claude will apply to the Codex P2 diff (published in advance)

1. `P2 DIFF SCOPE PASS` (1a).
2. In first-contact mode, the EXIT proposal is created at UTC second ∈ [:05, :07] for any BUY send second and settle time 0–15 s. The hold is ≥ 120 s, and the initial alignment adds < 60 s.
3. `market.quote()` and `market.bar_t()` for the EXIT are called **after** every alignment wait, the retry path included.
4. The invalid-data retry in first-contact mode re-aligns. Codex states an **explicit cumulative bound**: maximum retries × 60 s plus the 120 s hold, in seconds. The initial alignment bound and the total exposure under retries are reported separately.
5. No change to the count of `attempt()` calls, to `approve`, `execute`, `_rule_failures`, or to the closure and milestone logic. Exactly one EXIT approval opportunity in first-contact mode, as before.
6. Tests: the existing 370/214 pass. New tests cover the alignment second, the bound, ordering (wait before acquisition), the retry re-alignment, the BUY-refused path (no hold, no alignment), the non-first-contact path unchanged, and zero POST on any refusal.
7. The verifier self-test passes 11/11 on P2 unchanged.

Any failure of 1, 3 or 5 is **blocking** for Claude.
