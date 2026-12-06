# FD-RECON-1 privacy delta — HOLD
Activation NONE. Hub e42ddcbe4c0664439e3dda5b932b33aec675eb46. Prior HOLD ac69733e9b9aaed03c6f5a1ed7dabdcc6e4e55da. Candidate d981523dca294d6ad8c6836c28c52714e4229f34, tree c12796517167f7032973cd4a0c0ef9822384dfed. Independently matched exact bytes:

- Reader 03b9edfd231c0ae4d7767d7dc1368965c416e65c3789beef61bd43df905e2eae
- Tests 64969b30ef8cdc6ff3a5f9e1d221ddb69432b20a43faad8f41e5e42873e747dc
- Proposed release 4e4b6fec89be761812d81fb927a680fa672c89cef575932af92af72931c23d4b, names that reader and RT04 closure 8453cfd96b132ea11dcaa47ccc7f8fdc917cf51d6359537ba02b83a446a77b39. Unreleased.

17/17 selected offline tests passed (13 new privacy cases and four affected controls). Original numeric-account-in-status reproduction is closed: OTHER on stdout and RESULT, raw fee response withheld. Typed projection limits words by field and counts unknown keys. Raw-response checks defer writes until both account reads complete and normalize Unicode escape sequences, case and compatibility forms. Final check screens projected lines individually and together before writing RESULT or printing results.

Execution blocker: independently exercised a seven-digit synthetic activity id repeated in net_amount. The normal read entry point with synthetic transport returned 0 and emitted that identifier verbatim on stdout and in RESULT.txt. listing_ids drops normalized identifiers shorter than eight; numeric projection faithfully passes their text. The standing sanitized public return requires fee rows without IDs and gives no short-ID exception. Require a fail-closed short-ID path or equivalent protection and rerun the affected controls. No incident involving actual broker data.

Bounded operational limitation: a conservative privacy collision can stop a one-use read without a result. Generic alternate encodings and identifiers fragmented across fields remain outside demonstrated raw-file protection; this review establishes no blanket encoding guarantee. The demonstrated public-output failure alone blocks release. No broker access, broad regression or E1 replay. Return to GPT coordination.