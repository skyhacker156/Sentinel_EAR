"""Offline tests for ccr001/acquire.py (no network; fake responses carry no market data).
Run: python ccr001/test_acquire.py"""
import io
import json
from pathlib import Path
import sys
import tempfile
import urllib.error

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acquire as A


class Resp(io.BytesIO):
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def fake(gaps=(), dup_diff=False, fail_at=None, flaky=0):
    state = dict(n=0, flaky=flaky)

    def opener(req, timeout=30):
        q = req.full_url
        if state['flaky']:
            state['flaky'] -= 1
            raise urllib.error.HTTPError(q, 429, 'rate', {}, io.BytesIO(b''))
        state['n'] += 1
        if fail_at is not None and state['n'] == fail_at:
            raise urllib.error.HTTPError(q, 400, 'bad', {}, io.BytesIO(b'{"message":"bad"}'))
        s = A.calendar.timegm(A.time.strptime(q.split('start=')[1].split('&')[0], '%Y-%m-%dT%H:%M:%SZ'))
        e = A.calendar.timegm(A.time.strptime(q.split('end=')[1], '%Y-%m-%dT%H:%M:%SZ'))
        rows = [[t, 1, 2, 1, 2, 1] for t in range(e, s - 1, -A.GRAN) if t not in gaps]
        if dup_diff and rows:
            rows.append([rows[0][0], 9, 9, 9, 9, 9])
        return Resp(json.dumps(rows).encode())
    return opener


def main():
    ok = 0
    ws = A.windows()
    # 1 full-span windows: contiguous, non-overlapping, <=300 candles, exact bounds.
    assert ws[0][0] == A.START and ws[-1][1] == A.END - A.GRAN
    assert all(b[0] == a[1] + A.GRAN for a, b in zip(ws, ws[1:]))
    assert all((e - s) // A.GRAN + 1 <= 300 for s, e in ws)
    total = (A.END - A.START) // A.GRAN
    assert sum((e - s) // A.GRAN + 1 for s, e in ws) == total
    print('planned requests', len(ws), 'candle slots', total); ok += 1
    small = A.windows(A.CONF_FROM, A.CONF_FROM + 2000 * A.GRAN)
    d = Path(tempfile.mkdtemp())
    # 2 clean run: no flags, every response stored, seal written, prices never read.
    s = A.run(d / 'a', fake(), small, pause=0)
    assert s["protocol"] == "CCR-001-B-C2"
    assert s['integrity_flags'] == [] and s['missing_slots'] == 0 and s['prices_read'] is False
    assert len(list((d / 'a' / 'raw').iterdir())) == len(small) and (d / 'a' / 'SEAL.sha256').exists(); ok += 1
    # 3 gaps counted, coverage STOP above 1%.
    gaps = set(range(A.CONF_FROM, A.CONF_FROM + 30 * A.GRAN, A.GRAN))
    s = A.run(d / 'b', fake(gaps=gaps), small, pause=0)
    assert s['missing_slots'] == 30 and 'COVERAGE_OVER_1PCT_STOP' in s['integrity_flags']; ok += 1
    # 4 differing duplicate flagged.
    s = A.run(d / 'c', fake(dup_diff=True), small, pause=0)
    assert s['duplicates_differing'] > 0 and 'DUPLICATE_DIFFERING_STOP' in s['integrity_flags']; ok += 1
    # 5 non-retryable failure stops the run and is recorded.
    s = A.run(d / 'e', fake(fail_at=3), small, pause=0)
    assert not s['complete'] and 'INCOMPLETE_ACQUISITION' in s['integrity_flags'] and s['requests_made'] == 3; ok += 1
    # 6 429 retried then succeeds; refuses existing output directory.
    A.time.sleep, real = (lambda x: None), A.time.sleep
    s = A.run(d / 'f', fake(flaky=2), small[:2], pause=0)
    A.time.sleep = real
    assert s['complete']
    try:
        A.run(d / 'f', fake(), small[:1], pause=0)
        raise AssertionError('overwrote')
    except FileExistsError:
        pass
    ok += 1
    # 7 existing output folder WITHOUT raw/ is refused and its files are left byte-identical.
    g = d / 'g'
    g.mkdir()
    (g / 'summary.json').write_bytes(b'founder-existing')
    (g / 'manifest.csv').write_bytes(b'keep')
    try:
        A.run(g, fake(), small[:1], pause=0)
        raise AssertionError('accepted existing directory')
    except FileExistsError:
        pass
    assert (g / 'summary.json').read_bytes() == b'founder-existing' and (g / 'manifest.csv').read_bytes() == b'keep'
    assert sorted(x.name for x in g.iterdir()) == ['manifest.csv', 'summary.json']
    ok += 1
    print('PASS %d/7 (offline; fake responses, no market data)' % ok)


if __name__ == '__main__':
    main()
