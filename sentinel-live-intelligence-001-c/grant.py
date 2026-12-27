"""Authorization for live.py: an independent PASS that really exists, and a founder grant that works once.

Trust root: write access to the GitHub repository. A PASS counts only if it is the current tip of Codex's branch THERE, adds a PASS
record for this exact commit, and changes none of the reviewed files. A grant counts only where it was issued, and only once.
This module contacts GitHub through git. It never contacts a market venue.
"""
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time

REMOTE = 'https://github.com/skyhacker156/Sentinel_EAR'
PASS_REF = 'refs/heads/codex/sentinel-live-intelligence-001-c-c3-v'
PASS_FILE, PASS_HEAD = 'INDEPENDENT-PASS.txt', 'SENTINEL-LIVE-INDEPENDENT-PASS-1'
GRANT_HEAD = 'FD-LIVE-BINANCEUS-002'
MANIFEST = 'SHA256SUMS'
HOURS = 8
STAMP = '%Y-%m-%dT%H:%M:%SZ'


class Refused(Exception):
    pass


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=True)


def parse(data, head, keys, what):
    """Exact fields in any order. CRLF, LF, a byte-order mark and trailing blank lines do not change the meaning; anything else is refused."""
    try:
        text = data.decode('utf-8-sig').encode('ascii').decode('ascii')
    except UnicodeError:
        raise Refused(f'{what} is not plain text')
    lines = text.replace('\r\n', '\n').rstrip('\n').split('\n')
    if '\r' in text.replace('\r\n', '\n') or lines[0] != head:
        raise Refused(f'{what} is malformed')
    fields = {}
    for x in lines[1:]:
        k, sep, v = x.partition(': ')
        if not sep or k in fields or v != v.strip() or not v:
            raise Refused(f'{what} is malformed')
        fields[k] = v
    if set(fields) != set(keys):
        raise Refused(f'{what} does not have exactly the required fields')
    return fields


# ---- the independent PASS ----------------------------------------------------------------------------------------
def git(here, *args, codes=(0,)):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith('GIT_')}
    env.update(GIT_TERMINAL_PROMPT='0', GIT_NO_REPLACE_OBJECTS='1')
    try:
        r = subprocess.run(['git', *args], cwd=here, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=120)
    except (OSError, subprocess.SubprocessError):
        raise Refused(f'git {args[0]} could not run')
    if r.returncode not in codes:
        raise Refused(f'git {args[0]} failed, so the approval cannot be verified')
    return r.stdout


def candidate(here):
    """The exact commit and manifest of the files about to run. Any extra, missing or altered file is refused."""
    here = Path(here)
    head = git(here, 'rev-parse', '--verify', 'HEAD^{commit}').decode().strip()
    if git(here, 'status', '--porcelain', '--untracked-files=all', '--ignored', '--', '.').strip():
        raise Refused('the code folder has changed or extra files')
    data = (here / MANIFEST).read_bytes()
    listed = {}
    for x in data.decode('ascii').splitlines():
        if not re.fullmatch(r'[0-9a-f]{64}  [A-Za-z0-9_.-]+', x):
            raise Refused('the manifest is malformed')
        listed[x[66:]] = x[:64]
    tracked = set(git(here, 'ls-files', '-z', '--', '.').decode().strip('\0').split('\0'))
    if tracked != set(listed) | {MANIFEST}:
        raise Refused('the manifest does not cover exactly the files in the folder')
    for name, want in listed.items():
        if hashlib.sha256((here / name).read_bytes()).hexdigest() != want:
            raise Refused(f'checksum mismatch for {name}')
    return head, hashlib.sha256(data).hexdigest()


def independent_pass(here, commit, terms, remote=None, ref=None):
    remote, ref = remote or REMOTE, ref or PASS_REF
    if not isinstance(commit, str) or not re.fullmatch('[0-9a-f]{40}', commit):
        raise Refused('the verification commit is not a full commit identity')
    head, manifest = candidate(here)
    tip = git(here, 'ls-remote', '--refs', remote, ref).decode().split()
    if tip != [commit, ref]:
        raise Refused("that commit is not the current tip of Codex's verification branch on GitHub")
    git(here, 'fetch', '--quiet', '--no-tags', remote, ref)
    git(here, 'cat-file', '-e', commit + '^{commit}')
    if commit == head:
        raise Refused('the candidate cannot approve itself')
    if git(here, 'merge-base', head, commit, codes=(0, 1)).decode().strip() != head:
        raise Refused('the verification does not build on this candidate')
    prefix = git(here, 'rev-parse', '--show-prefix').decode().strip()
    changes = git(here, 'diff', '--name-status', '--no-renames', '-z', head, commit).decode().strip('\0').split('\0')
    if any(s != 'A' for s in changes[::2]):
        raise Refused('the verification branch altered reviewed files')
    fields = parse(git(here, 'cat-file', 'blob', f'{commit}:{prefix}{PASS_FILE}'), PASS_HEAD,
                   ('verdict', 'candidate_commit', 'manifest_sha256', 'scope', 'limits'), 'the PASS record')
    if fields != dict(terms, verdict='PASS', candidate_commit=head, manifest_sha256=manifest):
        raise Refused('the PASS record is not a PASS for this exact candidate, scope and limits')
    return dict(candidate_commit=head, manifest_sha256=manifest, verification_commit=commit)


# ---- the founder's single-use grant ------------------------------------------------------------------------------
def account_folder():
    """Asked of the operating system, never of an environment variable or an option, so it cannot be redirected by either."""
    if os.name == 'nt':
        import ctypes
        buf = ctypes.create_unicode_buffer(260)
        if ctypes.windll.shell32.SHGetFolderPathW(None, 0x1C, None, 0, buf) != 0 or not buf.value:      # local application data
            raise Refused('Windows did not give the account folder, so single use cannot be guaranteed')
        return Path(buf.value)
    import pwd
    return Path(pwd.getpwuid(os.getuid()).pw_dir) / '.local' / 'share'


def registry():
    return account_folder() / 'SentinelLabs' / 'live-grants'


KEYS = ('decision', 'candidate_commit', 'manifest_sha256', 'verification_commit', 'scope', 'limits', 'issued_utc', 'expires_utc')


def identity(fields):
    return hashlib.sha256(canon(fields).encode('ascii')).hexdigest()


def times(fields):
    out = []
    for k in ('issued_utc', 'expires_utc'):
        try:
            t = datetime.strptime(fields[k], STAMP).replace(tzinfo=timezone.utc)
        except ValueError:
            t = None
        if t is None or t.strftime(STAMP) != fields[k]:
            raise Refused('the grant times are malformed')
        out.append(t)
    return out


def issue(proof, terms, now=None):
    """Registers the grant, then returns its text. Without the registration the text is worthless."""
    now = (now or datetime.now(timezone.utc)).replace(microsecond=0)
    fields = dict(terms, **proof, decision='AUTHORIZE', issued_utc=now.strftime(STAMP), expires_utc=(now + timedelta(hours=HOURS)).strftime(STAMP))
    folder = registry()
    try:
        for x in ('issued', 'consumed'):
            (folder / x).mkdir(parents=True, exist_ok=True)
        gid = identity(fields)
        if (folder / 'consumed' / gid).exists():
            raise Refused('this grant was already used')
        with (folder / 'issued' / gid).open('xb') as f:
            f.write(canon(fields).encode('ascii'))
            f.flush()
            os.fsync(f.fileno())
    except OSError:
        raise Refused('the grant could not be registered')
    return '\n'.join([GRANT_HEAD] + [f'{k}: {fields[k]}' for k in KEYS]) + '\n', gid


def load(path):
    try:
        data = Path(path).read_bytes()
    except OSError:
        raise Refused('the grant file cannot be read')
    return parse(data, GRANT_HEAD, KEYS, 'the grant')


def consume(fields, proof, terms, now=None):
    """Checks everything, then claims the grant by creating its consumed record. Only one creation of a name can succeed.

    The claim is an exclusive create, never a rename. On Windows two processes that both opened the registration can each rename it to the
    same name, and both are told they succeeded, because the second renames the file onto itself.
    """
    now = now or datetime.now(timezone.utc)
    if any(fields[k] != v for k, v in dict(terms, **proof, decision='AUTHORIZE').items()):
        raise Refused('the grant is not for this exact candidate, verification, scope and limits')
    a, b = times(fields)
    if b != a + timedelta(hours=HOURS) or not a <= now < b:
        raise Refused('the grant is not current')
    gid, folder = identity(fields), registry()
    source, target = folder / 'issued' / gid, folder / 'consumed' / gid
    try:
        if target.exists():
            raise Refused('this grant was already used')
        if not source.exists():
            raise Refused('this grant was not issued here or was already used')
        record = canon(fields).encode('ascii')
        with target.open('xb') as f:            # the claim: O_EXCL, which is CREATE_NEW on Windows
            f.write(record)
            f.flush()
            os.fsync(f.fileno())
        # Only the one winner gets here. From now on the grant is spent, whatever happens.
        if source.read_bytes() != record:
            raise Refused('the grant registration does not match')
        for wait in [.05] * 40 + [None]:
            try:
                source.unlink()                 # so that deleting the consumed record cannot revive the grant
                break
            except PermissionError:             # on Windows another program, such as a virus scanner, may hold it for a moment
                if wait is None:
                    raise
                time.sleep(wait)
    except OSError:
        raise Refused('this grant was not issued here, was already used, or could not be marked as used')
    return gid
