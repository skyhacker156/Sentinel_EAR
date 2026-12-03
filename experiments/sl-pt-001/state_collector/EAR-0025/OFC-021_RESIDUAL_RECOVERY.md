# OFC-021 residual recovery resolution

**HOLD — no verified below-minimum BTC/USD Paper EXIT compatible with the limit-only founder release. Activation NONE.**

**Founder decision as supplied:** Path B selected. Residual exposure acceptance withheld pending clarification. All independent verification and operational gates remain mandatory. This records the dispatch, without creating a signature or releasing any gate. Candidate remains `f0dd74c6d1404c7d9e1f70a7e3cc1c810c1b2263`, tree `3f42399f5a4c89e6b871d669f3a98141f54fead8`.

## Evidence and compatibility

| Class | Finding |
| --- | --- |
| OBSERVED-F | Attempt 02, founder evidence `37d646aa618ed90be6e6c579999f5b1f45f20f4c`, establishes a rejected approximately $1.01 Paper BUY limit IOC with HTTP 403 / 40310000 and message citing 10. It supplies no SELL or liquidation test. |
| DOCUMENTED | The Trading API [Close a Position](https://docs.alpaca.markets/us/reference/deleteopenposition-1) endpoint is documented on Paper and creates a closing order. Documented inputs include quantity or percentage. It exposes no caller-selected limit price or TIF, and documents no BTC/USD below-minimum exception. An HTTP DELETE to that endpoint is order-capable. |
| DOCUMENTED, different API context | [Broker API FAQs](https://docs.alpaca.markets/us/v1.1/docs/broker-api-faq) describe SELLs as exempt from the FAQ's $1 BUY value check. That statement does not establish the behavior of the $10-style restriction observed in the founder's Trading API Paper account. The [Broker API close-position endpoint](https://docs.alpaca.markets/us/reference/closepositionforaccountbysymbol) is a separate product route. |
| DOCUMENTED | [Crypto Orders](https://docs.alpaca.markets/us/docs/crypto-orders) documents normal limit IOC support. It does not document a close-only exception to an order-notional or asset-quantity minimum. |
| UNVERIFIED | Whether the user's Paper BTC/USD full-position SELL limit IOC is exempt from cost-basis or quantity minima, how sub-grid dust is handled, and whether the Paper close-position endpoint accepts that residual. No authenticated broker call or exploratory order was made. |

## Specific recovery proposal

Route A: if Alpaca confirms that an ordinary full-position BTC/USD SELL limit IOC accepts this account's below-notional residual, obtain the exact minimum quantity, permissible precision, fee-adjusted available quantity rules and whether an exception requires selling the entire position. Record the response and independently check the resulting contract against the pinned recovery path. The current Path B implementation enforces $10.03 on EXIT and separately enforces the asset minimum and grid. A demonstrated exception therefore calls for an explicit reviewed policy or code change if it would permit terms the current pin rejects. Then require the revised digest, venue eligibility and verified position/fills, a separate written founder recovery release and fresh manual EXIT token. Never re-enter or top up. Confirm final exact flatness only from reconciled broker and journal evidence.

Route B: if only the close-position endpoint or a support-managed liquidation can handle the residual, leave it outside the current authority. The endpoint does not let the founder bind a limit price to the approved order. No dashboard or endpoint substitution. Any different order route would need separate founder scope, review and a procedure to reconcile its outcome. Until an eligible route is confirmed, preserve the incident open, original COID, reservations where unresolved, and verified fills. This is a governed disposition, not physical liquidation or recovery clearance. Founder expressly withheld acceptance of that residual risk for Run 03.

## Support inquiry — drafted, unsent

> For a personal Alpaca Paper Trading API account trading BTC/USD, a BUY limit IOC of about $1.01 was rejected with HTTP 403, code 40310000, and a message citing a minimum order amount of 10. If an IOC partially fills and leaves a BTC position below that amount, can a SELL limit IOC for the entire available position close it? Please confirm separately any minimum cost basis, asset quantity, quantity precision or fee-rounding conditions for the ordinary SELL and for the Paper Close a Position endpoint. Does the latter support BTC/USD below either minimum, and can the caller specify and enforce a limit price and IOC? If neither path closes a below-grid residual, is there a supported close-out procedure that preserves limit-order control? Please identify the applicable Paper Trading API rule or written specification.

Founder can send through the authorized support channel and preserve a sanitized reply. No credentials or internal binding artifacts are needed in this inquiry.

## Review routing

Gemini should assess whether a confirmed route fits the limit-only, per-leg governance or only leaves a governed open incident. This is Codex's research return. No new Gemini response was supplied for preservation or reconciliation. Keep original Gemini reply and Codex reconciliation separate when received. GPT's independent acceptance of the unchanged candidate remains a separate gate.
