# OFC-002 corrected C0

**READY FOR FOUNDER PREFLIGHT at the reviewed pin, subject to successful C0 and a separate founder D11 release. Activation NONE.**

The founder reported that the original Windows probe stopped on the protected child ACLs. The parent had the intended single-user ACL. The founder then reported `OFC-002 Windows precreated-directory probe PASS`, which covers the synthetic same-user reopen, competing-process lock refusal, and ACL checks on both directories and files. Codex reviewed the results remotely. The actual operational directory still requires C0.

Run this offline in Windows PowerShell 5.1 from the clean implementation checkout, under the Windows user who will run D11 and with no Sentinel process running. This is a first-use procedure. If the operational directory already contains anything, stop and preserve it.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $Impl = '1f157ece60dc231979ee00f596b97c7dc17f2cc7'
    $Tree = '283626bfb2f04bbd3648a37afb39dcaf36adf388'
    if ((git rev-parse HEAD) -ne $Impl -or (git rev-parse 'HEAD^{tree}') -ne $Tree -or (git status --porcelain)) {
        throw 'STOP: require the clean pinned implementation checkout.'
    }
    if (-not $env:LOCALAPPDATA) { throw 'STOP: LOCALAPPDATA unavailable.' }
    $Sid = [System.Security.Principal.WindowsIdentity]::GetCurrent().User.Value
    $Dom = Join-Path $env:LOCALAPPDATA 'SentinelEAR'
    if (Test-Path -LiteralPath $Dom) {
        $Item = Get-Item -LiteralPath $Dom -Force
        if (-not $Item.PSIsContainer -or ($Item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
            @(Get-ChildItem -LiteralPath $Dom -Force).Count -ne 0) {
            throw 'STOP: existing operational domain requires review.'
        }
    } else {
        New-Item -Path $Dom -ItemType Directory | Out-Null
    }
    icacls $Dom /inheritance:r /grant:r ("*$($Sid):(OI)(CI)F") | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'STOP: C0 ACL setup failed.' }

    function Assert-C0Acl([string]$Path, [bool]$Inherited) {
        $Acl = Get-Acl -LiteralPath $Path
        $Rules = @($Acl.GetAccessRules($true, $true, [System.Security.Principal.SecurityIdentifier]))
        $InheritBoth = [System.Security.AccessControl.InheritanceFlags]'ContainerInherit,ObjectInherit'
        if ($Acl.AreAccessRulesProtected -eq $Inherited -or $Rules.Count -ne 1 -or
            $Rules[0].IdentityReference.Value -ne $Sid -or $Rules[0].AccessControlType -ne 'Allow' -or
            $Rules[0].IsInherited -ne $Inherited -or
            $Rules[0].FileSystemRights -ne [System.Security.AccessControl.FileSystemRights]::FullControl -or
            $Rules[0].InheritanceFlags -ne $InheritBoth -or $Rules[0].PropagationFlags -ne 'None') {
            throw 'STOP: unexpected operational ACL.'
        }
    }

    Assert-C0Acl $Dom $false
    foreach ($Name in @('key', 'registry')) {
        $Child = Join-Path $Dom $Name
        New-Item -Path $Child -ItemType Directory | Out-Null
        Assert-C0Acl $Child $true
    }
    'OFC-002 operational C0 PASS'
}
```

Expected output is `OFC-002 operational C0 PASS`. Stop on any error. This block is statically reviewed. The equivalent scratch-directory creation sequence passed on the founder's Windows machine.

After a separate founder D11 release, follow Stage C of the [pinned founder runbook](https://github.com/skyhacker156/Sentinel_EAR/blob/f82d975349dd282d3ad8b5fb8653cb678c732df0/experiments/sl-pt-001/state_collector/EAR-0025/FOUNDER_COMMANDS.md). Require `PREFLIGHT_PASS`, `LIVE_READ_ONLY_PAPER`, the private receipt recorded, and the report manifest. Keep the report private. D2, D15 and D13 remain separate founder gates.
