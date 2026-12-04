# OFC-049 Codex independent Stage D reconstruction

**STAGE D VERIFIED — READY FOR FOUNDER D2R ADOPTION**

Activation NONE. Evidence commit `e07c242a195f9aefcceaf51217723a14d6ddbd61`.
Execution candidate `feed27281feeb524b082d7e1fba2af626c9a34d3`.

Verified the [Tier 2 export and manifest](run06-stage-d/) and matched the published Git blob hashes to the submitted bytes. Tier 2 SHA-256 `e84e9e8c63474daca197d1e2941d11a153bdb6bf333ac9f63d74a97d455e9249`.

Ran [the standalone reconstruction](reconstruct_run06_stage_d.py) with Python 3.12. It builds the 27 canonical policy fields from authorized inputs and pinned definitions without importing Sentinel. Sorted compact UTF-8 JSON hashes to `6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b`.

| Check | Reconstructed result |
|---|---:|
| BTC quantity increment | 0.000000001 BTC |
| Price increment | 0.000000001 USD |
| Minimum order size | 0.000016867 BTC |
| Minimum send bid after 20 bp proposal-to-send headroom | 52867.18374 |
| EXIT limit after separate 1% stress and price-grid rounding down | 52338.5119026 |
| BUY limit rounded up from ask | 52984.305 |
| BUY quantity rounded up to the quantity grid | 0.000192119 BTC |
| Post-fee sellable BTC after 0.25% fee model and rounding down | 0.000191638 BTC |
| Modeled EXIT notional | 10.0300477439904588 USD |
| Reservation rounded up to cents / R7 cap | 10.21 / 150 USD |
| BUY notional / R8 cap | 10.179291452295 / 300 USD |
| R12 equity gate on frozen equity of 3000 USD | 2700 USD |
| R20 Option B loss stop | 15 USD |

Independently checked the immediately lower BUY grid point of 0.000192118 BTC, which yields 0.000191637 BTC sellable and 10.0299954054785562 USD modeled EXIT notional. It fails the 10.03 USD modeled floor.

The Codex reconstruction was completed before receiving the [GPT return supplied in OFC-049](OFC049_GPT_INDEPENDENT_RETURN.md). All reported values agree. Codex inspected the sanitized export, manifest, Git blob hashes and pinned implementation definitions. The underlying account observations, private report manifest check and binding receipt remain founder-attested. Path B inputs remain conditional. No broker APIs or private artifacts were accessed for this reconstruction.

D2R requires a separate signed founder decision. D15R and D13 require their own releases.
