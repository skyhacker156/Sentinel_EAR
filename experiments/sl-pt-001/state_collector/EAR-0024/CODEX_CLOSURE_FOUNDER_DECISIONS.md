# EAR-0024-CX founder decision update

**HOLD. Activation NONE.** This updates the readiness decision record at `36fc5667a2a41ce07d4d881f955f5df79b666b43` using the independent findings on `5b36b845f95f4130dc9e0bcea7f4fa007982326d` and the Option B review tree `76de7e6df75b4abae26c4ed25d3663cb50430edb`.

| Decision | Status | Required action |
| --- | --- | --- |
| F03 Mode A | **ADOPTED in existing founder record** | Preserve the operational-test scope, smallest exitable size, 120-second hold and individual approval for every leg. |
| R20 | **PROPOSED** | Select A, 3% of verified equity, or B, min($15, 3%). Document the selection before adoptable D11. A hypothetical $3,000 produces $90 or $15. Neither is adopted. |
| CX-02 account binding | **CONDITIONAL** | Current in-memory attestations plus balance equality fail continuity. If the final design persists the keyed commitment, explicitly approve the exception below. |
| D9 source-access supersession | **PROPOSED where applicable** | Resolve the filed source-access proposal for the reviewers who rely on it. Record actual evidence access. |
| D11 | **CONDITIONAL / HOLD** | Pin an independently corrected candidate and selected R20 formula. Authorize one read-only paper preflight and preserve the verified original report privately. |
| D2 with D16, D18 and D8 | **CONDITIONAL / HOLD** | After fresh D11, verify the exact digest independently with private inputs. Explicitly adopt the selected R20 policy, marketable rounding, one authenticated state root, positive-only ambiguity resolution and exact flatness for re-entry. |
| D15 | **CONDITIONAL / HOLD** | Separately authorize read-only smoke after D2. Verify declined proposal, zero new intents, zero POSTs and the private journal on the same accepted root. |
| D13 | **CONDITIONAL / HOLD** | Separately authorize one attended round trip after D15 is accepted. Confirm same pin, policy, account and root, and sign the bounded incident procedure. |
| FD-I9 and evidence export | **PROPOSED / CONDITIONAL** | Select independent post-attempt reconstruction and approve private access and each public field. Keep raw reports, private identifiers, binding material, exact private policy digest and sensitive data in private custody. |
| Subsequent entries | **OUTSIDE FIRST-ROUND AUTHORITY** | Resolve provisional realized-loss booking and fee-posting evidence before a subsequent entry that relies on R20 or an accounting-finality claim. |

[Fully itemized readiness record](FOUNDER_DECISIONS.md) · [First-trade evidence checklist](FIRST_TRADE_EVIDENCE_CHECKLIST.md)

## CX-02 minimum policy exception if persistent binding is used

Proposed wording for explicit founder adoption:

> Sentinel may persist one versioned HMAC-SHA-256 commitment to the authenticated paper account identifier in the founder's OS-protected local state registry, solely to bind the accepted D11 report and the one registered paper state root to that same account at GENESIS, subsequent invocations and recovery. The local key shall be randomly generated and stored separately under OS user protection. Missing, mismatched or unreadable binding shall withhold authority. The raw identifier shall remain in memory, and the key, commitment and private registry shall stay outside logs, exported evidence, and version control. Approved public evidence may record only the binding check outcome.

This exception is conditional on choosing a persistent account-derived mechanism. The implementation still needs an exclusive authority registry with fail-closed behavior on a missing or conflicting registration and a separately governed handover. The exception authorizes no broker access and no execution.
