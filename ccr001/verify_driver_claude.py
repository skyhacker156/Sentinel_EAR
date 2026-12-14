"""CCR-001-D-V: Claude independent synthetic controls for driver ee1caab (on verified 8e428be).
Synthetic random-walk candles only; no historical data. Run from repo root:
    python -IB ccr001/verify_driver_claude.py"""
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import acquire as Q
import analysis as A
import driver as D
import integrity as I

R = []


def check(name, cond, detail=''):
    R.append(bool(cond))
    print(('PASS ' if cond else 'FAIL ') + name + (' | ' + str(detail) if detail else ''))


def archive(path, seed=13):
    n = (Q.END - Q.START) // Q.GRAN
    rng = np.random.default_rng(seed)
    step = np.where(rng.random(n) < 0.004, rng.normal(0, 0.03, n), rng.normal(0, 0.002, n))
    close = 10000 * np.exp(np.cumsum(step))
    open_ = np.concatenate([[10000.0], close[:-1]])

    class Resp(io.BytesIO):
        status = 200
        def __enter__(self): return self
        def __exit__(self, *a): return False

    def opener(req, timeout=30):
        q = req.full_url
        s = Q.calendar.timegm(Q.time.strptime(q.split('start=')[1].split('&')[0], '%Y-%m-%dT%H:%M:%SZ'))
        e = Q.calendar.timegm(Q.time.strptime(q.split('end=')[1], '%Y-%m-%dT%H:%M:%SZ'))
        rows = []
        for t in range(e, s - 1, -Q.GRAN):
            i = (t - Q.START) // Q.GRAN
            o, c = float(open_[i]), float(close[i])
            rows.append([t, min(o, c) * 0.999, max(o, c) * 1.001, o, c, 1.25])
        return Resp(json.dumps(rows).encode())
    real = Q.time.sleep
    Q.time.sleep = lambda x: None
    try:
        Q.run(path, opener, pause=0)
    finally:
        Q.time.sleep = real
    return hashlib.sha256((path / 'SEAL.sha256').read_bytes()).hexdigest()


def sums_ok(out):
    lines = (out / 'SHA256SUMS.txt').read_text().splitlines()
    names = [l.split('  ', 1)[1] for l in lines]
    good = all(hashlib.sha256((out / n).read_bytes()).hexdigest() == l.split('  ')[0] for l, n in zip(lines, names))
    return good, names


def main():
    base = Path(tempfile.mkdtemp())
    arch = base / 'arch'
    seal = archive(arch)

    # D1 end to end on a realistic synthetic full-plan archive: one analyze call, after integrity.json is on disk
    seen = {}
    real = A.analyze

    def spy(prices):
        seen['calls'] = seen.get('calls', 0) + 1
        seen['integrity_first'] = (out / 'integrity.json').exists() and not (out / 'results.json').exists()
        return real(prices)
    out = base / 'out1'
    with patch.object(D.analysis, 'analyze', side_effect=spy):
        code = D.execute(arch, seal.upper(), out)
    run = json.loads((out / 'run.json').read_text())
    res = json.loads((out / 'results.json').read_text())
    good, names = sums_ok(out)
    check('D1 single analyze call after integrity.json written', seen.get('calls') == 1 and seen['integrity_first'])
    check('D1b exit/status consistent and pins recorded', (code == 0) == (run['status'] == 'COMPLETE')
          and run['candidate'].startswith('8e428be') and run['verification'].startswith('35c7664')
          and run['external_seal_sha256'] == seal and run['economic'] == 'HFX-001 STOP',
          f"code={code} status={run['status']} {run.get('reason', '')} label="
          f"{res.get('primary', {}).get('decision', {}).get('label')}")
    check('D1c checksums: written last, cover all derived files, verify', good and names ==
          ['integrity.json', 'results.json', 'p_display.json', 'run.json']
          and sorted(p.name for p in out.iterdir()) == sorted(names + ['SHA256SUMS.txt']))
    rep, prices = I.inspect_archive(arch, seal)
    check('D1d integrity.json equals independent inspect_archive', json.loads((out / 'integrity.json').read_text()) == json.loads(json.dumps(rep)))
    again = json.loads(json.dumps(A.analyze(prices)))
    check('D1e results.json is the unmodified frozen return (deterministic re-derivation)', again == res)
    disp = json.loads((out / 'p_display.json').read_text())
    flat = []

    def walk(t, path=()):
        for k, v in t.items():
            if isinstance(v, dict):
                walk(v, path + (str(k),))
            elif k == 'p':
                flat.append(('/'.join(path + (k,)), v))
    walk(res)
    check('D1f p_display: every p listed once, raw unchanged, bounded=min(1,raw)',
          [(x['path'], x['raw']) for x in disp] == flat and
          all(x['bounded'] == (None if x['raw'] is None else min(1., x['raw'])) for x in disp), f'{len(disp)} p fields')
    check('D1g no raw candle values in outputs', not any(b'"raw"' in (out / n).read_bytes() and n == 'integrity.json' for n in names)
          and len((out / 'results.json').read_bytes()) < 2_000_000)

    # D2 integrity refusal: analysis never called; STOP recorded; exit 2
    out = base / 'out2'
    with patch.object(D.analysis, 'analyze') as call:
        code = D.execute(arch, '0' * 64, out)
    run = json.loads((out / 'run.json').read_text())
    check('D2 integrity STOP blocks analysis', code == 2 and call.call_count == 0 and run['stage'] == 'integrity'
          and not (out / 'results.json').exists() and json.loads((out / 'integrity.json').read_text())['status'] == 'STOP'
          and sums_ok(out)[0])

    # D3 frozen analysis STOP propagates; partial report preserved
    out = base / 'out3'
    with patch.object(D.analysis, 'analyze', return_value=dict(status='STOP', reason='E measured <100', counts={})):
        code = D.execute(arch, seal, out)
    run = json.loads((out / 'run.json').read_text())
    check('D3 analysis STOP -> exit 2, results kept', code == 2 and run['status'] == 'STOP'
          and run['reason'] == 'E measured <100' and json.loads((out / 'results.json').read_text())['status'] == 'STOP')

    # D4 unexpected exception: type only, no message leakage, no results, exit 2
    out = base / 'out4'
    with patch.object(D.analysis, 'analyze', side_effect=KeyError('price 43210.5 at 1700000000')):
        code = D.execute(arch, seal, out)
    txt = b''.join((out / n).read_bytes() for n in ('run.json', 'integrity.json'))
    check('D4 exception sanitized', code == 2 and b'43210' not in txt and json.loads((out / 'run.json').read_text())['reason'] == 'KeyError'
          and not (out / 'results.json').exists())

    # D5 raw p > 1 preserved; bounded projection = 1
    out = base / 'out5'
    fake = dict(status='COMPLETE', primary=dict(delta=dict(p=2.0, holm_p=None)), secondary=dict(x=dict(p=None)))
    with patch.object(D.analysis, 'analyze', return_value=fake):
        D.execute(arch, seal, out)
    disp = json.loads((out / 'p_display.json').read_text())
    check('D5 raw p=2.0 kept, bounded 1.0, null kept', json.loads((out / 'results.json').read_text())['primary']['delta']['p'] == 2.0
          and disp == [dict(path='primary/delta/p', raw=2.0, bounded=1.0), dict(path='secondary/x/p', raw=None, bounded=None)])

    # D6 existing output refused untouched; D7 nested output refused before creation (CLI path)
    out = base / 'out6'
    out.mkdir()
    (out / 'keep.txt').write_text('founder')
    with patch.object(sys, 'argv', ['driver.py', '--archive', str(arch), '--seal-sha256', seal, '--out', str(out)]), \
            patch.object(D.analysis, 'analyze') as call:
        code = D.main()
    check('D6 existing output refused, untouched, no analysis', code == 2 and call.call_count == 0
          and [p.name for p in out.iterdir()] == ['keep.txt'])
    nested = arch / 'derived'
    with patch.object(sys, 'argv', ['driver.py', '--archive', str(arch), '--seal-sha256', seal, '--out', str(nested)]):
        code = D.main()
    check('D7 output inside archive refused, nothing created', code == 2 and not nested.exists())

    # D8 limitation probe: a non-serializable (NaN) frozen return after the single analysis call
    out = base / 'out8'
    with patch.object(D.analysis, 'analyze', return_value=dict(status='COMPLETE', primary=dict(x=float('nan')))) as call:
        code = D.execute(arch, seal, out)
    run = json.loads((out / 'run.json').read_text())
    check('D8 reporting failure fails closed (STOP, stage reporting, no results.json)', code == 2 and call.call_count == 1
          and run['stage'] == 'reporting' and not (out / 'results.json').exists())

    print(f'CLAUDE DRIVER CONTROLS {sum(R)}/{len(R)} PASS (synthetic only; no historical data)')
    return 0 if all(R) else 1


if __name__ == '__main__':
    sys.exit(main())
