# OFC-204 independent delta verification

PASS on both OFC-199 scope defects. Recommend founder acceptance of corrected commit 4e8a2d6d153d5aa8b44cdede4b50d090f7c18d94, tree 952f263230a0c371da48d43e837220a121f06323, for the bounded experiment. Activation NONE.

- A fresh renewal and release using the predecessor experiment ID refused before START authority, intent or simulated POST.
- After a first START actually submitted an IOC BUY and ended canceled with zero fill, a new identity, renewal and digest could neither reuse the original manual predecessor nor chain from the START closure. Both paths added zero authority, intents and POSTs.
- The positive control used the manual b4a9233 production module with synthetic fixtures to produce an approved IOC BUY, canceled ZERO and NO_ENTRY. The corrected successor then produced one synthetic BUY and one SELL, closed ROUND_TRIP_COMPLETED_FLAT and required zero human order prompts. Both order authorizations recorded the START digest. Prior closure bytes and journal prefix were preserved.

Production constants independently matched the OFC-197 closure SHA-256 962e94dc14289492ee74b94686efef1b02409b0651004c7d82e475375cb38734 and manual release SHA-256 3332fc3dc458311b1700d3d653ad30bdf123589aa6e5f04de4b3df82a0e08a5d. The unmodified runtime refused the synthetic closure. Substituting its closure digest alone still refused the synthetic manual release. For positive and scope-isolation controls only, both constants were temporarily set in memory to the synthetic equivalents. Inspected the early release check and the runtime checks for closure bytes, journal re-verification, manual scope, release digest, prior START and used experiment IDs. Private historical bytes were not exercised.

Execution: check.py (exit 0), CPython 3.12, temporary home, sockets disabled. See results.txt for observed output and the control script for its invocation inputs. No broad regression, production edit, brokerage I/O or operational release. Separate founder acceptance and releases remain required; full certification requirements stand.
