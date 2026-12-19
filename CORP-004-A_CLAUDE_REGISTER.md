# CORP-004-A — Corporate institutional capability register (Claude)

Sentinel Labs / Subutai / CORP-004-A · 18 December 2026 · Assessment of the CORP-003-A sanitized returns only.

- No applications, spending, borrowing, account modifications or disclosure of identifiers. No numbers, addresses, e-mail addresses or account details appear in this file. HFX-001 economic STOP and Activation NONE preserved.
- **Inputs:** founder-relayed `SANITIZED_SUMMARY.md` and `sanitized_findings.csv`, CORP-003-A audit v2 (`7897606`).

**Audit scope and limits**
- 41 repositories owned by skyhacker156; all branches, tags and reachable history. **History cutoff: 31 December 2025.** Nothing committed in 2026 was searched; 2026 corporate work (for example in Sentinel_EAR) is absent from this register.
- 578 findings, deduplicated by content: 69 "document-like", 111 "plan", 398 "assertion or mention". These labels are the audit's **heuristic**. I re-classified the key items below by reading their masked contexts.
- 88 PDFs had their text searched. 5 binary documents were identified by name only.
- The audit could see only sample contexts. Every "verify" step below must be done against the original record holder (state, IRS, D&B, USPTO), not against the repositories.

**Evidence classes used here**

| Class | Meaning |
|---|---|
| **V** Verified original | An issuer's own document whose authenticity has been checked against the issuer. **No item reaches V from repositories alone.** |
| **H** Historical record | A contemporaneous transcription or log of an external document or event (for example a logged state notice or a logged letter). Shows that something was received; not proof of content. |
| **A** Unverified assertion | Internal or AI-generated narrative claiming a status ("executed", "ingested", "global identity"). |
| **P** Proposal or plan | Intended future actions, templates and strategies. |

## 1. Corporate identity

**PDP Group Inc.**
- **No mention anywhere: 0 of 578 findings**, in any repository, before 2026.
- Jurisdiction, formation date and status are **unresolved**. Nothing in the repositories supports Massachusetts or any other state.
- Possible explanations: it was formed outside these repositories' period; its records were never committed; or it is named differently in the records.
- **Verification:**
  - entity-name searches in the Secretary of State business databases of each plausible state, starting with any state named in the founder's own paper records;
  - the founder's DUNS and IRS records for the entity.
- **Cost:** free searches.
- **Dependency:** none. This is the first action.

**Sentinel Labs LLC: Massachusetts LLC, approval dated 10 November 2025 — class H.**
- A logged "Notice of Approval" transcription (Sentinel_Continuum, inbound record 0001) and consistent references across repositories.
- **Verification:** the Massachusetts Corporations Division public record (status, annual-report standing).
- **Cost:** free.

**Operating agreement — class P/A.**
- A v1.0 operating agreement received from a "legal template service" was logged on 1 December 2025 (single member, manager-managed).
- No evidence that it was executed.
- **Verification:** locate the signed copy. If none exists, executing one is low-cost and protects the liability shield, but it is the founder's decision.

## 2. Compliance

- **Sentinel Labs LLC annual report:** due 10 November 2026 (CORP-002-A); status unverified. The repositories cannot show it, because of the cutoff.
- **Liability-shield hygiene:** an EIN/bank-separation blueprint dated 23 November 2025 exists (class P). Whether a separate business account was actually opened is not established before the cutoff. Separation is legally meaningful; the blueprint is not evidence that it happened.
- **Notarization claims — class A.** A "notarization verification record" (8 December 2025) refers to OpenTimestamps hashing. That is a timestamp proof that a file existed, not a legal notarization; it should not be described as notarized.

## 3. Banking

- **Banking offers — class H, not accounts.** Logged physical marketing letters from three banks addressed to the business (Nov 2025).
- **PayPal and Wise — class A.** Referenced across repositories. CORP-002-A records a PayPal business account; the Wise account is still unlocated.
- **Verification:** the founder's own account access. Nothing to do in the repositories.
- **Benefit:** separation of business and personal funds only. No borrowing or new accounts are proposed.

## 4. Dun & Bradstreet

**D-U-N-S number issued — class H/A.**
- A PDF titled "D-U-N-S® Number" sits in a **public** repository. Its masked context shows a number and narrative framing ("global corporate identity").
- A D&B e-mail was logged in late November 2025.
- The number itself is a publicly listed business identifier, not a secret. The surrounding narrative overstates what it does.

**D&B credit-building — class P, rejected.**
- Ledgers describe vendor net-30 trade lines (e.g. Uline, Grainger), "expected Paydex timeline", USPS eVS and UPS corporate accounts as credit-building rails.
- CORP-002-A rejected these: they require purchases made in order to manufacture credit history.

**Verification and benefit**
- **Verification:** D&B's free lookup of the entity's own record (correct name and address only).
- **Benefit:** a DUNS is useful only if a counterparty asks for one. Federal registration now uses the SAM.gov UEI, not the DUNS.

## 5. USPS enterprise infrastructure

**Essentially absent — class P only.**
- Of 48 mail-related findings, 45 belong to the internal "Sentinel City Post Office": a narrative log of e-mails and letters inside Sentinel_Continuum. **It is not USPS infrastructure.**
- The only USPS references are plans (eVS in a ledger).
- eVS is a high-volume commercial shipping system with no use at the current scale.
- **Register entry:** no USPS enterprise capability exists, and none is recommended.
- **Practical benefit available instead:** USPS Informed Delivery and correct business mailing addresses. These are already on the founder's to-do list; both are free.

## 6. Intellectual property ownership — **contradiction to resolve**

**Two internal documents claim the assignment is done — class A.**
- *Patent Assignment Charter v1.0* (28 Nov 2025): formally records transfer from the founder to Sentinel Labs LLC (Massachusetts).
- *Root Assignment of Inventions v1.0*: "Executed & Sealed 07 December 2025", described as absolute and irrevocable.

**Contemporaneous and later records say it is not.**
- A 4 December 2025 note (private repository): the USPTO "knows the patent exists, but not that it is assigned to Sentinel Labs LLC yet".
- The founder's own records later in 2026: the IP assignment is **unexecuted**.

**What this means.** An assignment counts against third parties only when it is properly executed, and in practice when it is **recorded with the USPTO** (assignment recordation). Neither is evidenced. Treat ownership as **with the founder individually** until a signed instrument and a USPTO recordation are confirmed. This matters for any transfer of the entities to his daughter: the entities hold no recorded IP today.

**International filing — class P.** A "PCT request form" how-to (8 Dec 2025) and a note on the foreign filing license. No evidence that a PCT application was filed.

**Verification**
- USPTO Patent Center or the public assignment database: whether any assignment is recorded against the application or patent;
- the application's own status;
- whether a signed paper assignment exists.

**Cost**
- Verification is free.
- Recording an assignment carries a USPTO fee, which should be confirmed with the USPTO before any decision.
- Drafting the assignment properly is advisable given the prior record of §112 enablement gaps.

## 7. Potential public exposure of sensitive records — **highest priority**

The audit flagged items in **public** repositories whose masked contexts show sensitive categories:

- **Sentinel-Nexus-with-4-D- (public):**
  - the D-U-N-S PDF;
  - corporate ledgers v1.2 and 2.0, whose terms include "account number", EIN, D&B, articles and certificate of organization, and operating agreement;
  - a "DBA structure" note;
  - product white papers.
- **SITF (public):** *Corporate Ledger.pdf* (8 Dec 2025), whose terms include "account number", bank, EIN, D&B and USPTO.
- **Sentinel_Continuum (public):**
  - the EIN-related SITF forecast;
  - the operating agreement;
  - the patent assignment charter;
  - mail logs quoting the business address and the founder's operational e-mail addresses;
  - a **trade-secret confidentiality statement** naming a protected method. Publishing material designated as a trade secret can destroy trade-secret protection; this is a legal point to confirm with counsel.
- **Sentinel_Boardroom (public):** the EIN and bank-separation blueprint.

**Caveats**
- The sanitized files show only one sample context per finding, and some `[MASKED]` marks are false positives (for example the word "token" in a title).
- Whether actual EIN, SSN, account numbers or keys are in these public files can be established **only from the local raw files**.
- Masked-context hits in private repositories (Sentinel-Labs-LLC, Stuart) are lower risk.

**Verification:** run, on the founder's machine, a count by public repository of EIN-like, SSN-like and key-like patterns in `raw/findings_raw.jsonl`, printing counts only (command in the chat return).

**Recovery actions,** in order and decided by the founder:
- (a) Make the affected repositories private. This is free, but it is an account change, so it is not done here.
- (b) If real secrets or account numbers are confirmed, rotate or close them at the issuer. Deleting a file does not remove it from git history or from existing clones and forks.
- (c) A history rewrite only after (a) and (b), with care. It is not authorized here.

## 8. Register summary

| Capability | Class | Verify with | Recovery action | Benefit | Cost | Depends on |
|---|---|---|---|---|---|---|
| PDP Group identity and jurisdiction | none | SoS databases, own papers | Locate formation record | Ability to dissolve or maintain correctly | Free | — |
| Sentinel Labs LLC existence | H | MA Corporations Division | Confirm status; file report if owed | Liability shield, legal home for IP | $500/yr if kept | — |
| Operating agreement | P/A | Signed copy | Execute if missing | Supports shield | Low | LLC kept |
| Bank separation | P/A | Own accounts | Confirm separate account | Supports shield | $0 | LLC kept |
| D-U-N-S | H/A | D&B own-record lookup | Correct name and address only | Counterparty requests only | Free | — |
| D&B credit, trade lines, eVS | P | — | **Reject** | None | Purchases | — |
| USPS enterprise | P | — | None; Informed Delivery instead | Mail visibility | Free | — |
| IP assignment to LLC | A (contradicted) | USPTO assignment records | Execute and record properly, or keep personal ownership | Entity holds IP for succession | USPTO fee plus drafting | LLC status; patent status |
| PCT / foreign filing | P | Patent Center | None unless filed | — | — | IP decision |
| Public exposure | flagged | Local raw count | Private repos; rotate real secrets | Protects identifiers and trade secrets | Free | — |

## 9. Recommended next waypoint

**Run the local public-exposure count** on the CORP-003-A raw files: counts only, no values shown, under ten minutes, and nothing changes.

That single result decides whether step 7's recovery (making repositories private, rotating credentials) is urgent before anything else. In parallel, and free:
- the PDP Group name search;
- the Sentinel Labs LLC status lookup.

The 2026 portion of history remains unsearched. Run the audit with no cutoff later, reusing the existing mirrors, to complete the picture.
