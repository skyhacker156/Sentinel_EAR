"""CONV-001-FREEZE: external Git anchoring and binding checks around conv.py (which is unchanged).

  python conv001/freeze.py anchor RUN MAPPING.json      write conv001/anchor/ANCHOR.json (commit + push it)
  python conv001/freeze.py verify RUN COMMIT            before session 1 and before scoring: MATCH or exit 2
  python conv001/freeze.py check-mapping RUN MAPPING.json COMMIT   founder-local; records MATCH/MISMATCH only
  python conv001/freeze.py ledger RUN                   after 54/54: RESPONSES.sha256 (commit + push it)
  python conv001/freeze.py score RUN COMMIT             conv.score + bindings; any mismatch forces VOID

COMMIT is the full 40-hex SHA of the published commit that added ANCHOR.json. It is never replaced.
"""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from conv001 import conv as cv  # noqa: E402

REPO = cv.HERE.parent
ANCHOR_PATH = 'conv001/anchor/ANCHOR.json'
SALT = re.compile(r'[0-9a-f]{32,}')


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def bindings(run, mapping=None):
    run = Path(run)
    b = {'protocol_sha256': sha(cv.PROTOCOL), 'conv_py_sha256': sha(cv.HERE / 'conv.py'),
         'freeze_py_sha256': sha(Path(__file__)), 'manifest_sha256': sha(run / 'MANIFEST.sha256'),
         'sessions_csv_sha256': sha(run / 'sessions.csv')}
    if mapping is not None:
        b['mapping_direct_sha256'] = sha(mapping)
    return b


def check_mapping_file(mapping):
    m = json.loads(Path(mapping).read_text(encoding='utf-8-sig'))
    if sorted(m) != ['A', 'B', 'C', 'salt'] or not isinstance(m['salt'], str) or not SALT.fullmatch(m['salt']):
        raise SystemExit('refused: mapping must be {"A": ..., "B": ..., "C": ..., "salt": "<32+ lowercase hex>"} '
                         '(the salt stops the published digest being guessed from product names)')
    return m


def anchor(run, mapping):
    run = Path(run)
    check_mapping_file(mapping)
    ok, bad = cv.manifest_ok(run)
    if not ok:
        raise SystemExit(f'refused: local manifest does not verify: {bad}')
    if (run / 'mapping.sha256').read_text(encoding='utf-8').strip() != sha(mapping):
        raise SystemExit('refused: private mapping differs from the sealed mapping.sha256')
    out = REPO / ANCHOR_PATH
    if out.exists():
        raise SystemExit(f'refused: {ANCHOR_PATH} already exists; the published reference is never replaced')
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(dict(protocol_commit='12eed9aa43be063e937647e89850077615559ba3',
                                   **bindings(run, mapping)), indent=1, sort_keys=True) + '\n', encoding='utf-8')
    print(f'wrote {ANCHOR_PATH}; commit and push it, then use that commit SHA for verify/score')


def published_anchor(commit):
    if not re.fullmatch(r'[0-9a-f]{40}', commit or ''):
        return None, 'anchor commit must be a full 40-hex SHA'
    remote = subprocess.run(['git', '-C', str(REPO), 'branch', '-r', '--contains', commit],
                            capture_output=True, text=True)
    if remote.returncode or not remote.stdout.strip():
        return None, 'anchor commit is not on any fetched remote branch (unpublished)'
    shown = subprocess.run(['git', '-C', str(REPO), 'show', f'{commit}:{ANCHOR_PATH}'], capture_output=True)
    if shown.returncode:
        return None, f'{ANCHOR_PATH} not found in anchor commit'
    return json.loads(shown.stdout), None


def verify(run, commit):
    """Return a list of binding mismatches (empty = MATCH)."""
    a, err = published_anchor(commit)
    if err:
        return [err]
    reasons = []
    ok, bad = cv.manifest_ok(run)
    if not ok:
        reasons.append(f'local manifest mismatch: {bad}')
    for k, v in bindings(run).items():
        if a.get(k) != v:
            reasons.append(f'{k} differs from published anchor')
    if 'mapping_direct_sha256' not in a:
        reasons.append('published anchor lacks mapping_direct_sha256')
    return reasons


def check_mapping(run, mapping, commit):
    """Founder-local. Writes only MATCH/MISMATCH; the mapping content never enters the run folder."""
    a, err = published_anchor(commit)
    result = 'MISMATCH' if err or a.get('mapping_direct_sha256') != sha(mapping) else 'MATCH'
    (Path(run) / 'mapping_check.json').write_text(json.dumps(dict(result=result, anchor_commit=commit)) + '\n',
                                                 encoding='utf-8')
    print(result)
    return result


def ledger(run):
    run = Path(run)
    if (run / 'RESPONSES.sha256').exists():
        raise SystemExit('refused: RESPONSES.sha256 already exists')
    lines = [f'{sha(run / "responses" / (sid + ".txt"))}  responses/{sid}.txt' for sid, *_ in cv.sessions()]
    (run / 'RESPONSES.sha256').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(f'RESPONSES.sha256 {sha(run / "RESPONSES.sha256")}  (commit and push before scoring)')


def ledger_ok(run):
    run = Path(run)
    try:
        want = dict(reversed(l.split('  ', 1)) for l in (run / 'RESPONSES.sha256').read_text(encoding='utf-8').splitlines())
    except OSError:
        return ['RESPONSES.sha256 missing']
    names = {f'responses/{sid}.txt' for sid, *_ in cv.sessions()}
    if set(want) != names:
        return ['RESPONSES.sha256 does not list exactly the 54 responses']
    return [f'{n} changed after ledger' for n in sorted(names) if sha(run / n) != want[n]]


def score(run, commit):
    run = Path(run)
    reasons = verify(run, commit)
    try:
        mc = json.loads((run / 'mapping_check.json').read_text(encoding='utf-8'))
        if mc.get('result') != 'MATCH' or mc.get('anchor_commit') != commit:
            reasons.append('private mapping check is not MATCH against this anchor')
    except OSError:
        reasons.append('mapping_check.json missing (run check-mapping first)')
    reasons += ledger_ok(run)
    out = cv.score(run)  # unchanged scorer; its own manifest check also applies
    if reasons:
        out['void_reasons'] = out['void_reasons'] + [f'binding: {r}' for r in reasons]
        out['classification'] = 'VOID'
    pairs = {}  # paired repeat-response codes, kept for reporting
    for m in cv.MODELS:
        for s in cv.REPEATS:
            cP = cv.code(cv.read_response(run / 'responses' / f'{m}-P{s}.txt'))[0]
            cR = cv.code(cv.read_response(run / 'responses' / f'{m}-R{s}.txt'))[0]
            pairs[f'{m}-R{s}'] = dict(primary_code=cP, repeat_code=cR,
                                      diff=out['secondary']['repeat_diffs'][f'{m}-R{s}'])
    out['repeat_pairs'] = pairs
    out['anchor_commit'] = commit
    out['responses_ledger_sha256'] = sha(run / 'RESPONSES.sha256') if (run / 'RESPONSES.sha256').exists() else None
    (run / 'score.json').write_text(json.dumps(out, indent=1, default=str), encoding='utf-8')
    print(out['classification'], '| F =', out['F'], '| M =', out['M'], '| void:', out['void_reasons'])
    return out


if __name__ == '__main__':
    a = sys.argv
    if len(a) == 4 and a[1] == 'anchor':
        anchor(a[2], a[3])
    elif len(a) == 4 and a[1] == 'verify':
        r = verify(a[2], a[3])
        print('MATCH' if not r else 'MISMATCH -> VOID: ' + '; '.join(r))
        raise SystemExit(0 if not r else 2)
    elif len(a) == 5 and a[1] == 'check-mapping':
        raise SystemExit(0 if check_mapping(a[2], a[3], a[4]) == 'MATCH' else 2)
    elif len(a) == 3 and a[1] == 'ledger':
        ledger(a[2])
    elif len(a) == 4 and a[1] == 'score':
        score(a[2], a[3])
    else:
        raise SystemExit(__doc__)
