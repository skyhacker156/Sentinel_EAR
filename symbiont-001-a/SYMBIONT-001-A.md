# SYMBIONT-001-A | Independent architectural assessment

Sentinel Labs / Subutai · Claude · 26 December 2026. Public documentation and literature only. No implementation, employer-system access, authentication,
expenditure or host modification. All STOP dispositions preserved. **Activation NONE.**

**Provenance gap.** The prototype (sentinel-symbiont-001.endearingwaffle257.chatgpt.site) failed to load at its own site. Nothing in it was inspected.
The evidence below is the dispatch's description of it.

## Return: HOLD, narrowed. STOP for the credit-union application.

- **General mechanism:** HOLD for one pre-registered, frozen-engine experiment (Section 7). It needs separate authorization and a charter check under A6′.
- **Credit-union application:** STOP at the architectural level. Reasons in Section 5.
- **No novelty, viability or superiority is supported.**

## 1. What the Wikipedia prototype shows

- **The endpoint discovery follows a published convention.** MediaWiki pages advertise their API in the page head through Really Simple Discovery
  (`<link rel="EditURI" ... api.php?action=rsd>`). WordPress does the same with a `rel="https://api.w.org/"` link. Reading that link is standard
  client behaviour, not adaptation.
- **The adapter was written by hand**, by a model with disclosed prior exposure to MediaWiki documentation.
- **Five of five read requests on a public, unauthenticated, documented API** tests whether the adapter works. It does not test whether the system adapts.

**What it is:** known-protocol integration with self-description. The dispatch's own qualifier is correct, and the evidence supports nothing beyond it.

## 2. How it differs from existing categories (task 1)

| Category | What it does | Real difference from the proposition |
|---|---|---|
| API integration | Engineers code against a documented or vendor-supplied API | The proposition claims discovery without per-vendor engineering. The prototype did per-vendor engineering |
| RPA | Recorded or scripted UI automation, maintained by people | The proposition claims discovery and a unified model, not scripts. LLM-driven RPA now narrows this gap |
| iPaaS | Prebuilt, vendor-maintained connectors plus workflow orchestration | Connectors are sanctioned and supported. The proposition assumes the host need not cooperate |
| Enterprise search | Indexes content for retrieval | Read-only content. The proposition includes capabilities and actions |
| AI browser agents | Operate a UI step by step at run time | The proposition wants a **persistent model** of the host, learned once and reused. This is the only real distinction, and research has already reached it (Section 6) |
| Protocol standards (MCP) | The host or vendor publishes a typed tool interface | The opposite approach: the host describes itself, so no assimilation is needed |

## 3. What could be automated without vendor-specific engineering (task 2)

| Capability | Automatable generically? | Condition |
|---|---|---|
| Finding self-described interfaces (RSD, WordPress link headers, OpenAPI, GraphQL introspection, MCP) | **Yes** | Only where the host already publishes one |
| Inferring request and response schemas from observed traffic | **Largely** | Existing tools do it. Coverage is limited to what was exercised |
| Naming and describing endpoints | Plausibly | Labels are guesses until verified |
| Read-only queries that can be compared with what the UI shows | Yes, with a verifier | Ground truth is the visible page |
| **Write operations, state changes, side effects** | **No** | Effects cannot be verified safely without the host's cooperation or a sandbox |
| Authentication, session handling, MFA | No | Must not be automated without authorization |
| Cross-system identity resolution (the same member in each system) | No | Needs business rules and data the observer does not own |
| Business semantics (what a field means, which action is permitted) | No | Not recoverable from traffic alone |

## 4. Would an intermediate representation help? Do recent AI advances change feasibility? (tasks 3 and 4)

**Representation.** A layered model is coherent: OpenAPI or GraphQL schemas for capabilities, an entity graph for relationships, and workflow contracts
with preconditions and postconditions. Research already builds most of it:
- reverse-engineering website functionality into deterministic tools (WALT);
- compiling self-generated skills into verified contracts with repair (ContractSkill);
- polymorphic, cross-site skills (PolySkill).

The reported failure mode is what matters here. **Self-generated procedural skills give negligible or negative average benefit** (SkillsBench, as reported
by ContractSkill), and learned skills tend to overfit one site (PolySkill). **Reuse across fundamentally different hosts is unproven.**

**AI advances.** Models now lower the cost of the long tail: drafting adapters, inferring schemas, writing descriptions. They do not supply verification or
authorization.

Live-web reliability on unseen sites is still modest:
- Operator reached 61% on Online-Mind2Web (300 tasks on 136 sites) with human evaluation, against 87% self-reported on WebVoyager.
- A 2026 audit measured 68.6%.

**Net:** AI makes building integrations cheaper. It does not make unsupervised assimilation of high-stakes systems trustworthy.

## 5. Credit-union application (task 5)

**The named systems, where identified:**
- XP2: Fiserv account-processing core.
- Prism: analytics, described as having a prebuilt Fiserv interface.
- Genesys: contact-centre platform.
- Alkami: digital banking.
- Vertifi: remote-deposit capture, a CUSO.
- Vitu: vehicle title and registration.
- PartnerCare: not identified.

All are authenticated, stateful, regulated and contracted.

**Why STOP:**
1. **Authorization.** Any observation of these systems is employer-system access. It needs the institution's written approval, vendor contract review and
   information-security sign-off. This dispatch excludes it. Nothing here should be tried on a live employer system.
2. **Regulation.** Credit unions carry full third-party and AI due-diligence responsibility (NCUA 07-CU-13, 01-CU-20, AI resource hub). A tool that learns
   undocumented vendor interfaces creates exactly the unvetted dependency those letters target.
3. **Contracts.** Core and digital-banking vendors usually reserve access through licensed integration programmes (for example, Jack Henry's VIP).
   Reverse-engineering traffic may breach licence terms.
4. **Incumbents already sell the target outcome:** a unified agent desktop over core, CRM and contact centre.
   - NovelVox Credit Union Agent Accelerator (with RingCentral and Zoom);
   - Uniphore U-Assist at Velera, the largest U.S. CUSO;
   - Consilium for Webex;
   - MNET CoreAccess+ for 8x8.

   These use sanctioned integrations.
5. **Vendors are publishing interfaces.** Nymbus shipped an MCP server for core banking in April 2026. As vendors expose MCP, the assimilation layer loses its
   reason to exist.

## 6. Strongest competitor and main unresolved obstacle (task 6)

**Strongest competing technology**
- **For the general mechanism:** learned-tool and skill-induction web agents (WALT and its successors), combined with traffic-to-spec tools (Spectral,
  Praetorian Vespasian, Browserbase browser-to-api) and harvested-skill workflows (Browserbase Autobrowse). Together they cover discovery, typed tools and reuse.
- **For the credit-union case:** unified-agent-desktop vendors with sanctioned core integrations (Section 5), and vendor-published MCP servers.

**Most significant unresolved obstacle: verified semantics of write operations on a host that does not cooperate.** Neither the observer nor the user can
confirm, without the host's help, that a discovered action does what its label says, only that, and safely. Read-only discovery is close to solved where
a verifier exists. Writes are not. Authorization sits on top of this as a hard non-technical limit.

## 7. Cheapest decisive experiment (task 7)

**Purpose:** distinguish adaptation from engineered integration. **This is a protocol to authorize, not authorization to run it.**

**Design: frozen engine, held-out host**
1. **Freeze.** Commit the discovery engine and hash it before any target is named. After that, no site-specific code, prompt or configuration may change.
   Any human edit after the freeze counts as **failure**, not as a fix.
2. **Draw the host after the freeze**, by pre-committed random draw from a pre-listed pool. The pool must be public, read-only and login-free, and permit
   automated access under robots.txt and the terms of service. Exclude sites on platforms with a published discovery convention or famous public API
   (MediaWiki, WordPress, Socrata/CKAN, GitHub). Suitable candidates: a municipal or library catalogue search, a public transit departure board, or a
   university course catalogue, each backed by an undocumented JSON or XHR endpoint.
3. **Fix the task in advance.** Discover at least 3 read-only capabilities. Answer 5 pre-registered queries, chosen by someone other than the engine's author,
   via the discovered interface.
4. **Ground truth:** the same 5 queries done by hand in the site's own UI. Answers must match exactly, or under a pre-stated normalization.
5. **Control:** the same engine on a MediaWiki site with its RSD link removed from the HTML. This separates "found the convention" from "found the
   interface".
6. **Verdict rule:**
   - success needs at least 4 of 5 matches on the held-out host, with zero post-freeze edits;
   - anything less, or any edit, is "engineered integration".

**Cost:** one session, no money, read-only, two hosts. **Remaining limit:** models have seen much of the public web, so even a held-out site may be partly
memorized. Record the model, its training cutoff and the site's age.

## 8. Surviving differentiator

**At most one:** a persistent, verifiable read-only capability model of a host, built by observation and checked against the host's own UI. It is narrow.
It overlaps WALT-type research. It is valuable mainly where a host has no published interface. It earns no claim until Section 7 succeeds. The biological
symbiosis framing adds no technical content.

## 9. Conditions on any further step

- **Charter:** A6′ requires founder authorization for any new exploration within existing resources. This assessment opens nothing.
- **Section 7** needs its own dispatch, a frozen protocol and independent verification before it runs.
- **No employer system** is in scope, now or later, without the institution's written authorization through its own channels.

## Sources

- RSD and MediaWiki discovery: https://en.wikipedia.org/wiki/Really_Simple_Discovery ; https://phabricator.wikimedia.org/T27648
- WordPress discovery: https://developer.wordpress.org/rest-api/discovery/
- Online-Mind2Web: https://arxiv.org/abs/2504.01382 ; Emergence WebVoyager audit: https://arxiv.org/abs/2603.29020
- WALT: https://arxiv.org/abs/2510.01524 ; ContractSkill: https://arxiv.org/abs/2603.20340 ; PolySkill: https://arxiv.org/abs/2510.15863 ;
  SkillShift-Bench: https://arxiv.org/abs/2610.33528
- Traffic-to-spec: https://arxiv.org/abs/2603.23852 ; https://github.com/romain-gilliotte/spectral ;
  https://portal.praetorian.com/changelog/introducing-vespasian-api-discovery-and-specification-generation ;
  https://mcpservers.org/agent-skills/browserbase/browser-to-api ; https://www.browserbase.com/blog/autobrowse
- MCP: https://www.manageengine.com/it-operations-management/cxo-focus/insights/mcp-servers.html ;
  Nymbus: https://dev.to/om_shree_0709/banks-got-their-first-mcp-server-heres-what-nymbus-actually-built-40l3
- Incumbents: https://marketplace.zoom.us/apps/TKyXehYoSjS-AodTrBnSvA ; https://uniphore.com/?p=37788 ;
  https://apphub.webex.com/applications/consilium-unified-agent-desktop-for-banking-consilium-software ; https://www.8x8.com/products/integrations/mnet
- Vendors: Fiserv XP2: https://legacy.gomarquis.com/?p=58159 ; Prism: https://cumanagement.com/node/46286 ; Vertifi: https://cutimes.com/2013/02/04/eight-more-cus-commit-to-vertifi-mobile-rdc
- NCUA: https://www.ncua.gov/files/supervisory-letters/LCU2007-13ENC.pdf ;
  https://ncua.gov/regulation-supervision/regulatory-compliance-resources/credit-union-artificial-intelligence-ai-resources ;
  Jack Henry VIP: https://jackhenry.com/for-vendors

Author's assessment, not independently reviewed. Vitu's role is from general knowledge and was not verified; PartnerCare was not identified.
**Activation NONE.**
