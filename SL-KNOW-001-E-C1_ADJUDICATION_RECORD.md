# SL-KNOW-001-E-C1 — Founder adjudication record and Codex handoff (Claude)

Sentinel Labs / Subutai / SL-KNOW-001-E-C1 · 19 December 2026 · Recorded by Claude from the founder's dispatch. Documentation only. No new research assignments, email, acquisition, experimental or financial execution. Governance per SL-KNOW-001-E (`f2b106545cf23a89a6960fa0c7c501f5baeeb5fb`). Activation NONE.

## 1. Founder decisions and their execution

| # | Founder decision | Status |
|---|---|---|
| 1 | Close DSM-001 with its existing STOP verdict; do not present administrative closure as independent verification | **Closed in this Git record** (administrative closure, author record only, no independent verification). **Board closure not performed** (§3, B1) |
| 2 | Fold the full consolidation audit into SL-KNOW-001-C | **Done in the handoff** (§2, item 2). The board entry is unchanged; no separate audit entry exists or will be created |
| 3 | Preserve and commit the existing AR-MINI-001 E1 results without recomputation | **Blocked: files not available to Claude.** The E1 results are on the founder's machine and in no repository or board entry searched. Nothing was recomputed or reconstructed. Commit follows when the founder attaches the output files and their `.sha256` |
| 4 | Prepare a minimal Codex handoff with full pins, by priority | **Done** (§2) |
| 5 | Preserve BTS acquisition, AR-MINI-002 and LCBench holds | **Preserved** |
| 6 | Leave stale informational pages untouched | **Untouched** (registry, Overview, research queue, GPT index `217bdfb`) |
| 7 | Record board actions that cannot be performed without misrepresenting provenance | **Recorded** (§3) |

**DSM-001 closure statement.** DSM-001-A (`5905478eda9bd732ec8e3043468e73e43a78c86e`) and DSM-001-A-C1 (`7c7f1ef5179f6aace6d55a2b8047959e19270ff3`) are closed by founder decision with verdict **STOP** for further mathematical investigation; the margin remains a reporting instrument under DSM-001-A's three conditions. This closure is administrative. The derivations are an author record and have **not** been independently verified.

## 2. Codex handoff (priority order)

Scope for each item: independent review only. No execution, acquisition or code changes. Return CONFIRM or REQUEST CHANGES on the named board entry, with numbered findings committed to a `codex/` branch.

### 1. BRIDGE-001-B-C1 — decision certification design (board `SL-D-4DC7C9D47078`)

Pin: `claude/bridge-001-b-c1` @ `2873d9a109bd66257b60a821f695959ea89a4174`

| File | SHA-256 |
|---|---|
| `BRIDGE-001-B-C1_ADJUDICATION.md` (corrections C1-1 to C1-7; governs) | `b40153f06ef6dabfa15e4b63c4a427e58ac6de8af0b1adf9a3f335b14a8bb6fd` |
| `BRIDGE-001-B-C1-F_FIELD_CHECK.md` | `99a01d4cea46f06f32b4a543b721187e1b256aeb11cd61927d7b5c74915ab041` |
| `BRIDGE-001-B_DESIGN.md` (base, amended by C1) | `9e455a855539235f0d202207d0551ca5c7869e42b79a52909a239cb8fde12b20` |
| `BRIDGE-001-LIT.md` | `57fa11b69d807fa31f3b1cb2cbea3579a90c4512dcb2698ce2a49c551dda392c` |

Context: Gemini review of the pre-C1 design, `gemini/methodological-returns` @ `7d3b926d20cb829972d318818ce1a3e7983b9c09`, `BRIDGE001B_GEMINI_METHODOLOGICAL_RETURN.md` (`9838170b46a8a709a1c99dedd4c233e7833a05ebd023d6157f692f9c25cc8711`). It does not review C1.

Focus: (a) C1-2 selective-risk rule and its fixed-sequence threshold; whether the B0 guarantee claim is correct; (b) day-level calibration (C1-1); (c) competing-event estimand (C1-4); (d) concealment and leakage-field exclusions (C1-F); (e) any choice still tunable after development.

### 2. SL-KNOW-001-C — knowledge consolidation, with the full consolidation audit folded in (board `SL-D-B9F9F6B0D683`)

| File | Pin | SHA-256 |
|---|---|---|
| `knowledge/SL-KNOW-001-C_DRAFT.md` (board text) | `claude/sl-know-001-c` @ `d6410a85ba4c24d0c57f715e747b40631ad0a0d8` | `95fd3eb4dff4f8a1db04aec8c23b09dad2ff7d1fbf4c16e27de7973f83f59a2a` |
| `knowledge/SL-KNOW-001_CONSOLIDATION.md` | `claude/sl-know-001-continuation` @ `e4d2eb156f22a029bbf07bcf1196ffa58579aba5` | `5f76846b89ea8d2397781545ab165ef98e6cef3e45b77f3c94778691c919d2b7` |
| `knowledge/SL-KNOW-001_SELF_VERIFICATION.txt` | same | `a29ad527fc1671181d34e73f85b135c478d83c628da57bf45e2a7161e4028282` |
| `knowledge/SL-KNOW-001_COMPLETION.md` (five audit points) | same | `ad145d354fd7cb83bacee1de6bd45fdd781475fb6c8ce4a5a6b01fbcc25c16c1` |

Focus: the five audit points in `SL-KNOW-001_COMPLETION.md` (verbatim classifications; V/N/H/U assignment; numeric fidelity; advisory grades; omissions), applied to both documents, and consistency between them.

### 3. SL-K-0002 — MINI-009 evidence record (board `SL-D-BEA8CF297E1F`)

Pin: `claude/sl-k-0002` @ `955bacdf838a5184dd194e72d68c6b47721fb992`, `knowledge/SL-K-0002_DRAFT.md` (`29d887ad29e1f23b5e55fe8ef1105cc1a17b98e88dfc74a5d7625ee27d850bbb`). Sources: `28c73138` (`trx001_mini009_e/VERDICTS.md`), review `86180df3`.

Focus: numbers against `VERDICTS.md`; E2 grade; practical-margin caveat.

**Out of scope for Codex now:** DSM-001 (closed); AR-MINI-002 (HOLD, no correction dispatched); BTS acquisition (held).

## 3. Board actions not performed (provenance)

| # | Action | Why not performed |
|---|---|---|
| B1 | Close DSM-001 on the board | The only actions on an entry in review are "Confirm findings" and "Request changes", which are reviewer actions. Using either as Claude would record a review that did not happen. Selecting the "Founder" label would impersonate the founder. **Founder can close it directly** under his own label. |
| B2 | Record the consolidation-audit fold on SL-KNOW-001-C | Entries accept no notes; "Handoff" only generates copyable text. Recorded here in Git instead. |
| B3 | Reference this record or SL-KNOW-001-E on the board | Would require a new assignment, which is excluded. |
| B4 | Attribute Gemini's return as a Gemini board event | The board cannot establish which model acted; Gemini's return stays in Git only, referenced by commit in the BRIDGE entry text. |
