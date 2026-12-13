# JANUS / CONV-001-FREEZE-V | Conditional PASS

Candidate 10dbb29cb959803ec4a3480fdef0da5485e5889a against protocol 12eed9aa43be063e937647e89850077615559ba3. B1 closed for separately authorized preparation and, after publication and verification, separately authorized 54-session elicitation. Carry forward unaffected C1-V findings from 59768e9a0fd14fb2894bcc71ade100c09d432beb. This report grants no authority.

## Evidence

- Source manifest 8/8 matched. SHA-256 6dc024d171eb0535ae1747aa5c4ecb257eb8ea69f9bfbd937ef8debe48c68274. Unchanged conv.py 09c2610a80bdf30984d1ad88c50149c4a243a39f732025fd0c350e19a0e8abb8. New freeze.py ed75801bd1e47bc2d22f144690e5b4b413245dfeb7794a374d4d2fcaaa7894e6.
- Six targeted tests passed. Separate temporary Git repository and local bare remote probes reproduced a private mapping substitution giving MISMATCH and VOID, and edited C6 prompt plus recomputed local manifest passing locally but failing the original anchor and forcing VOID.
- Positive run verified both scorer hashes, six paired repeat entries, NUMERIC/NONE with null difference and unchanged hashes for all 54 synthetic replies including BOM/CRLF. Response alteration failed local verification. Altering both response and local ledger passed local verification but failed comparison to the original published Git blob.

## Required founder controls

1. Use a clean exact candidate with source manifest verified before anchoring. Keep the salted private mapping outside Git and the run. Verify three distinct products and versions manually. Publish the anchor and record its original full SHA A independently before session 1. Fetch origin, verify the intended remote branch contains A, run freeze.py verify and check-mapping against A before elicitation. Require fresh MATCH. Never replace A. Keep identifying replies private.
2. At 54/54, create the ledger once and publish it byte-for-byte. Record its full commit L independently. Avoid line-ending conversion on publication. The wrapper checks a local ledger and cached mapping result only. With $A and $L set to the original recorded full SHAs, run from the repository root in PowerShell. Stop on any mismatch or failed command. Do not regenerate evidence.

```powershell
$R = 'C:\conv001_run'
git fetch origin
if ($LASTEXITCODE) { throw 'Fetch failed' }
git merge-base --is-ancestor $A $L
if ($LASTEXITCODE) { throw 'Wrong anchor lineage' }
git merge-base --is-ancestor $L origin/founder/conv-001-anchor
if ($LASTEXITCODE) { throw 'Ledger publication unverified' }
$pub = git rev-parse --verify "${L}:conv001/anchor/RESPONSES.sha256"
if ($LASTEXITCODE) { throw 'Missing published ledger' }
$localBlob = git hash-object --no-filters "$R\RESPONSES.sha256"
if ($LASTEXITCODE -or $pub -cne $localBlob) { throw 'Ledger mismatch' }
py -3.12 conv001\freeze.py verify $R $A
if ($LASTEXITCODE) { throw 'Anchor mismatch' }
py -3.12 conv001\freeze.py check-mapping $R C:\private\conv001_mapping.json $A
if ($LASTEXITCODE) { throw 'Mapping check failed' }
py -3.12 conv001\freeze.py score $R $A
if ($LASTEXITCODE) { throw 'Scoring failed' }
```

3. Use the wrapper only. Inspect classification including VOID even on exit zero. Publish score before revealing the mapping. Git primitives tested offline on Linux, PowerShell not executed. Fixed SHA selection, publication, fresh mapping check, no intervening edits, session isolation and single scoring remain operator-controlled. No actual elicitation, PRED-002 access, paid resources or financial execution. All existing holds preserved.
