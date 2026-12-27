"""Launcher boundaries, offline. Runs run_live.ps1 with stand-ins for `py` and `w32tm`. Skipped where no PowerShell exists.
On Windows it uses powershell.exe (5.1); elsewhere pwsh, or the program named in SENTINEL_PWSH."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
NT = os.name == 'nt'
SHELL = os.environ.get('SENTINEL_PWSH') or shutil.which('powershell' if NT else 'pwsh')


@unittest.skipUnless(SHELL, 'no PowerShell on this machine')
class Launcher(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(tmp.cleanup)
        top = Path(tmp.name)
        self.code, self.bin, self.home, self.log = top / 'code', top / 'bin', top / 'home', top / 'calls.txt'
        self.code.mkdir(), self.bin.mkdir(), self.home.mkdir()
        for p in HERE.iterdir():
            if p.is_file():
                shutil.copy(p, self.code)
        if NT:
            (self.bin / 'py.cmd').write_text(f'@echo off\necho %*>>"{self.log}"\necho %* | findstr /C:"%FAIL_ON%" >nul && exit /b 7\nexit /b 0\n')
            (self.bin / 'w32tm.cmd').write_text('@echo off\necho 16:00:01, %OFFSET%\n')
        else:
            (self.bin / 'py').write_text(f'#!/bin/sh\necho "$@" >> "{self.log}"\ncase "$*" in *"$FAIL_ON"*) exit 7;; esac\nexit 0\n')
            (self.bin / 'w32tm').write_text('#!/bin/sh\necho "16:00:01, $OFFSET"\n')
            for p in self.bin.iterdir():
                p.chmod(0o755)

    def go(self, stage, fail='nothing-fails', offset='-00.0045000s'):
        env = dict(os.environ, PATH=str(self.bin) + os.pathsep + os.environ['PATH'], USERPROFILE=str(self.home), FAIL_ON=fail, OFFSET=offset,
                   DOTNET_SYSTEM_GLOBALIZATION_INVARIANT='1', POWERSHELL_TELEMETRY_OPTOUT='1')
        self.log.unlink(missing_ok=True)
        r = subprocess.run([SHELL, '-NoProfile'] + (['-ExecutionPolicy', 'Bypass'] if NT else []) + ['-File', str(self.code / 'run_live.ps1'), '-Stage', stage],
                           env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=120)
        return r.returncode, r.stdout, self.log.read_text().splitlines() if self.log.exists() else []

    def test_check_runs_preflight_and_both_suites_only(self):
        code, out, calls = self.go('Check')
        self.assertEqual((code, len(calls), 'CHECK OK' in out), (0, 3, True))
        self.assertTrue('live.py preflight' in calls[0] and 'test_live.py' in calls[1] and 'test_c1.py' in calls[2])
        self.assertTrue(all(x.startswith('-3.12 -B ') for x in calls))

    def test_authorize_only_hands_over(self):
        code, _, calls = self.go('Authorize')
        self.assertEqual((code, len(calls)), (0, 2))
        self.assertIn('live.py authorize --root', calls[1])
        self.assertEqual(list(self.home.rglob('*.txt')), [])         # the script itself writes no grant
        self.assertEqual(self.go('Authorize', fail='authorize')[0], 7)

    def test_run_needs_a_grant_file_and_passes_the_clock(self):
        code, out, calls = self.go('Run')
        self.assertEqual((code, len(calls), 'REFUSED' in out), (2, 1, True))
        f = self.home / 'SentinelEvidence' / 'LIVE001' / 'FD-LIVE-BINANCEUS-002.txt'
        f.parent.mkdir(parents=True)
        f.write_text('x')
        code, _, calls = self.go('Run')
        self.assertEqual(code, 0)
        self.assertIn('--auth', calls[1])
        self.assertTrue(calls[1].endswith('--clock-offset=-00.0045000'))
        self.assertTrue(self.go('Run', offset='+01.5000000s')[2][1].endswith('--clock-offset=01.5000000'))
        code, out, calls = self.go('Run', offset='error: 0x800705B4')
        self.assertTrue('WARNING' in out and 'clock-offset' not in calls[1])
        self.assertEqual(self.go('Run', fail='live.py run')[0], 7)

    def test_altered_or_missing_file_stops_before_python(self):
        for name in ('live.py', 'grant.py'):
            p = self.code / name
            old = p.read_bytes()
            p.write_bytes(old + b'#')
            self.assertEqual((self.go('Run')[0], self.go('Run')[2]), (2, []))
            p.unlink()
            self.assertEqual((self.go('Authorize')[0], self.go('Authorize')[2]), (2, []))
            p.write_bytes(old)

    def test_failed_preflight_stops_everything(self):
        for stage in ('Check', 'Authorize', 'Run'):
            code, _, calls = self.go(stage, fail='preflight')
            self.assertEqual((code, len(calls)), (2, 1))

    def test_plain_ascii(self):
        (HERE / 'run_live.ps1').read_bytes().decode('ascii')


if __name__ == '__main__':
    unittest.main()
