# OFC-088 Run07B Stage D — independent Codex arithmetic

**STAGE D VERIFIED — READY FOR FOUNDER D2R ADOPTION** (Codex return). Activation NONE.

- Run07B P2 implementation ac66815bfd0bbabfdb71e8e62ded82db88502a6d.
- Authorized export and manifest at 7b4ab55e94f53d125a93faad455390642cb35cd8. Codex fetched the published bytes and verified the manifest. Export SHA-256 d5891e48b374be43229e672c8915e6a702664e608011da85dba1a1877bc6094d.
- Executed [standalone reconstruction](reconstruct_run06_stage_d.py) without importing Sentinel. All 27 fields reconstructed and matched. Canonical digest e66c81df6c6ffab6117c6c3186b401ee4d085446e814aad76ecbb119b83ac2c4.
- Compared every policy field against Tier 2 at e07c242a195f9aefcceaf51217723a14d6ddbd61. The sole change is min_order_size from 0.000016867 to 0.000022733 BTC. Fresh quote and quote-dependent sizing are outside the policy digest.

| Check | Reconstructed |
| --- | ---: |
| BUY limit | 44093 USD |
| BUY quantity | 0.000230878 BTC |
| BUY notional / R8 cap | 10.180103654 / 300 USD |
| Reservation / R7 cap | 10.21 / 150 USD |
| Equity gate R12 / frozen equity | 2700 / 3000 USD |
| R20 loss stop | 15 USD |
| Minimum send bid after 20 bp | 43991.90986 USD |
| Stressed EXIT limit with separate 1% stress | 43551.9907614 USD |
| Sellable after modeled 0.25% BTC fee and grid rounding | 0.000230300 BTC |
| Modeled EXIT notional | 10.0300234723504200 USD |
| One BUY tick lower, modeled EXIT notional | 10.0299799203596586 USD |

The previous tick fails the modeled 10.03 USD EXIT floor. Quantity and price increments are each 0.000000001 in their respective units. Fees, venue floor and cost basis are modeled. Account observations and private report manifest verification remain founder-attested. Codex inspected only the authorized published bytes, manifest and prior export. No private report, binding materials or broker connectivity. Claude's engine-route return and GPT standalone verifier execution are separate. This return carries no adoption or order authority. P3 candidate a462f6f620af634628d81522f73741465481cc84 remains available for independent offline verification.
