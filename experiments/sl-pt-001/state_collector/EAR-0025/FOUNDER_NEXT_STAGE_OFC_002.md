# OFC-002 founder instructions

**HOLD. Activation NONE.** The next step is offline verification on native Windows. Run the following from the implementation checkout in Windows PowerShell 5.1, as the Windows user intended for the later paper run. The probe uses a new directory under LocalAppData. It makes no changes to the operational SentinelEAR directory. Keep all local details private and return only the pass or stop outcome.

```powershell
$Impl = '1f157ece60dc231979ee00f596b97c7dc17f2cc7'
$Tree = '283626bfb2f04bbd3648a37afb39dcaf36adf388'
if ((git rev-parse HEAD) -ne $Impl -or (git rev-parse 'HEAD^{tree}') -ne $Tree -or (git status --porcelain)) {
    throw 'STOP: require the clean pinned implementation checkout.'
}
if (-not $env:LOCALAPPDATA) { throw 'STOP: LOCALAPPDATA is unavailable.' }
$Sid = [System.Security.Principal.WindowsIdentity]::GetCurrent().User.Value
$Probe = Join-Path $env:LOCALAPPDATA ('SentinelEAR-OFC002-' + [guid]::NewGuid().ToString('N'))
New-Item -Path $Probe -ItemType Directory -ErrorAction Stop | Out-Null
icacls $Probe /inheritance:r /grant:r ("*$($Sid):(OI)(CI)F") | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'STOP: probe ACL setup failed.' }

function Assert-PrivateAcl([string]$Path, [bool]$Inherited) {
    $acl = Get-Acl -LiteralPath $Path -ErrorAction Stop
    $rules = @($acl.GetAccessRules($true, $true, [System.Security.Principal.SecurityIdentifier]))
    if ($acl.AreAccessRulesProtected -eq $Inherited -or $rules.Count -ne 1 -or
        $rules[0].IdentityReference.Value -ne $Sid -or
        $rules[0].AccessControlType -ne 'Allow' -or
        $rules[0].IsInherited -ne $Inherited -or
        $rules[0].FileSystemRights -ne [System.Security.AccessControl.FileSystemRights]::FullControl) {
        throw 'STOP: unexpected effective ACL in private-domain probe.'
    }
}
Assert-PrivateAcl $Probe $false
Push-Location -LiteralPath './harness'
try {
    $ProbeCode = @'
from pathlib import Path
import subprocess
import sys
from sl_pt_001i import binding

home = Path(sys.argv[1])
report = home / "synthetic_report.json"
report.write_text("{}", encoding="utf-8")
binding.record_d11_receipt(home, report, "OFC002-SYNTHETIC")
child = """
from pathlib import Path
import sys
from sl_pt_001i import binding
home = Path(sys.argv[1])
report = home / "synthetic_report.json"
expected = binding.commitment(binding.load_key(home), "OFC002-SYNTHETIC")
if binding.load_registry(home)["d11_receipts"][binding.file_sha256(report)] != expected:
    raise SystemExit("STOP: binding did not reopen")
try:
    binding.acquire_authority(home)
except binding.BindingRefused as exc:
    if "authority is held" not in str(exc):
        raise
else:
    raise SystemExit("STOP: another process acquired authority")
"""
lock = binding.acquire_authority(home)
try:
    subprocess.run([sys.executable, "-B", "-c", child, str(home)], check=True, timeout=20)
finally:
    binding.release_authority(lock)
binding.release_authority(binding.acquire_authority(home))
'@
    $ProbeCode | & py -3.12 -B - $Probe
    if ($LASTEXITCODE -ne 0) { throw 'STOP: Windows binding probe failed.' }
} finally {
    Pop-Location
}
Assert-PrivateAcl (Join-Path $Probe 'key') $true
Assert-PrivateAcl (Join-Path $Probe 'key\binding.key') $true
Assert-PrivateAcl (Join-Path $Probe 'registry') $true
Assert-PrivateAcl (Join-Path $Probe 'registry\registry.json') $true
'OFC-002 Windows probe PASS'
```

Expected output is `OFC-002 Windows probe PASS`. Any command failure or unexpected ACL stops progression. The scratch probe is founder-executed platform evidence. Codex must review its outcome and update the disposition before D11. The probe is statically reviewed and awaits native execution.

After Codex posts READY, run C0 in the pinned [Claude runbook](https://github.com/skyhacker156/Sentinel_EAR/blob/f82d975349dd282d3ad8b5fb8653cb678c732df0/experiments/sl-pt-001/state_collector/EAR-0025/FOUNDER_COMMANDS.md) and verify its ACL for the actual operational directory. The ACL check is required because the Windows binding code relies on the directory's protection. C0 alone conveys no D11 release.

Only after a separate founder D11 release, use Stage C in that runbook. The pinned source confirms the read-only command, accepted report verdict and source, receipt line, and receipt refusal exit code 3. Stop on any failed check or missing receipt. Keep the report outside Git and preserve its manifest. D2, D15 and D13 each still require their own authorization.
