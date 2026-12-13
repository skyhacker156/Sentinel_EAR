"""PRED-002-I-C2 founder-local campaign commands (run from the repository root).

  python -m pred002.campaign sizing ROOT --release-id ID --start-utc 2026-12-14T15:00:00Z
  python -m pred002.campaign sizing-check ROOT             # count-only sizing gate on ROOT/sizing (section 6)
  python -m pred002.campaign schedule ROOT                 # validate ROOT/schedule.json, print SHA-256
  python -m pred002.campaign slot ROOT --index K           # write slot K authorization and capture 15 min
  python -m pred002.campaign missed ROOT --index K         # mark slot K missed (only after its window)
  python -m pred002.campaign progress ROOT                 # integrity and counts only; writes progress.json
  python -m pred002.campaign evaluate ROOT                 # once, only after slot 50 exists

Layout: ROOT/schedule.json, ROOT/sizing/, ROOT/auth/, ROOT/slot01 ... ROOT/slot50.
Nothing here prints features, returns or any model output before `evaluate`.
"""
import argparse
import asyncio
import hashlib
import json
from pathlib import Path
import time

from pred002 import admission as adm


def slot_dir(root, k):
    return Path(root) / f'slot{k:02d}'


def present(root):
    """Slots 1..n that exist, contiguous from 1. A gap is an error (slots run in order)."""
    n = 0
    while n < adm.N_EVAL and slot_dir(root, n + 1).exists():
        n += 1
    if any(slot_dir(root, k).exists() for k in range(n + 2, adm.N_EVAL + 1)):
        raise adm.AdmissionError('slot directories are not contiguous from slot01')
    return [slot_dir(root, k) for k in range(1, n + 1)]


def schedule(root):
    raw = (Path(root) / 'schedule.json').read_bytes()
    return adm.check_schedule(raw), hashlib.sha256(raw).hexdigest()


def cmd_sizing(a):
    root = Path(a.root)
    lo = adm.utc_ns(a.start_utc)
    hi = lo + 4 * 3600 * adm.SEC
    from datetime import datetime, timezone
    auth = dict(release_id=a.release_id, purpose='sizing', candidate_digest=adm.candidate_digest(),
                not_before_utc=a.start_utc,
                not_after_utc=datetime.fromtimestamp(hi // adm.SEC, timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
                campaign_index=None, sizing_release_id=None, sizing_raw_sha256=None, schedule_sha256=None,
                **adm.LIMITS['sizing'])
    root.mkdir(parents=True, exist_ok=True)
    path = root / 'sizing_authorization.json'
    with path.open('x', encoding='utf8') as fh:
        json.dump(auth, fh, indent=1)
    print(f'wrote {path}\nnext: python -m pred002.capture --out {root / "sizing"} --authorization {path}')


def sizing_evidence(d):
    """Count-only sizing gate (protocol section 6). Never reads features, returns or model output."""
    from pred002 import replay as rp
    d = Path(d)
    meta = json.loads((d / 'session.json').read_text(encoding='utf8'))
    summ = json.loads((d / 'summary.json').read_text(encoding='utf8'))
    auth_bytes = (d / 'authorization.json').read_bytes()
    checks = {}
    auth = adm.check_authorization(auth_bytes, meta['start_utc_ns'], sizing_evidence=True)
    checks['sizing_purpose'] = auth['purpose'] == 'sizing' == meta['purpose'] and \
        hashlib.sha256(auth_bytes).hexdigest() == meta['authorization_sha256']
    raw = (d / 'raw.jsonl').read_bytes()
    lines = raw.split(b'\n')
    if lines and lines[-1] == b'':
        lines.pop()
    bad_outer = bad_body = ordinal_breaks = foreign = 0
    for i, line in enumerate(lines):
        try:
            r = json.loads(line)
        except ValueError:
            bad_outer += 1
            continue
        if r.get('ord') != i:
            ordinal_breaks += 1
        if r.get('session') != meta['session']:
            foreign += 1
        try:
            body = json.loads(r['body'])
            if not isinstance(body, dict):
                raise ValueError
        except (ValueError, KeyError, TypeError):
            bad_body += 1
    stats = summ.get('stats', {})
    checks['raw_integrity'] = (bad_outer == 0 and ordinal_breaks == 0 and foreign == 0 and raw.endswith(b'\n')
                               and summ.get('raw_bytes') == len(raw) == stats.get('bytes')
                               and stats.get('frames') == len(lines))
    checks['no_unparseable_bodies'] = bad_body == 0
    checks['stop_duration'] = summ.get('stop') == 'duration'
    r = rp.replay_file(d / 'raw.jsonl')
    checks['acks_9_of_9'] = r.ack_ok
    validity, lag99, faults = {}, {}, 0
    for sym, q in r.p.items():
        snaps = r.snaps[sym]  # denominator: every 10 s snapshot of the session, not 30 s decisions
        validity[sym] = dict(valid=sum(v['valid'] for v in snaps.values()), snapshots=len(snaps))
        lag99[sym] = rp.pct(q.lags, .99) / 1e6 if q.lags else None
        faults += q.tf['skipped'] + q.tf['repeated_or_reversed'] + q.tf['hb_disagree']
    checks['book_valid_95pct_of_10s_snapshots'] = all(
        v['snapshots'] and v['valid'] / v['snapshots'] >= 0.95 for v in validity.values())
    checks['zero_trade_continuity_faults'] = faults == 0
    checks['lag_p99_below_1s'] = all(x is not None and x < 1000 for x in lag99.values())
    largest = max((v[2] for v in stats.get('per_stream', {}).values()), default=0)
    checks['largest_frame_below_16MiB'] = 0 < largest < 16 << 20
    lim = adm.LIMITS['evaluation']
    checks['frames_bytes_below_half_limits'] = len(lines) < lim['frames'] / 2 and len(raw) < lim['bytes'] / 2
    eligible = sum(1 for x in rp.build_rows(r) if x['valid'] and x['nli'] is not None and x['ret_30s_bp'] is not None)
    checks['eligible_rows_at_least_68'] = eligible >= 68
    counts = dict(lines=len(lines), raw_bytes=len(raw), raw_sha256=hashlib.sha256(raw).hexdigest(),
                  unparseable_outer=bad_outer, unparseable_bodies=bad_body, ordinal_breaks=ordinal_breaks,
                  foreign_session_lines=foreign, book_validity_10s=validity, lag_p99_ms=lag99,
                  trade_continuity_faults=faults, largest_frame_bytes=largest, eligible_rows=eligible)
    return dict(passed=all(checks.values()), checks=checks, counts=counts,
                note='counts only; sizing is excluded from evaluation; no features, returns or model output')


def cmd_sizing_check(a):
    out = sizing_evidence(Path(a.root) / 'sizing')
    (Path(a.root) / 'sizing_check.json').write_text(json.dumps(out, indent=1, default=str), encoding='utf8')
    for k, v in out['checks'].items():
        print(f"{'PASS' if v else 'FAIL'}  {k}")
    print('SIZING GATE', 'PASSED' if out['passed'] else 'FAILED', '- raw sha256', out['counts']['raw_sha256'])


def cmd_schedule(a):
    windows, h = schedule(a.root)
    print(f'schedule OK: {len(windows)} slots, first {windows[0][0]}, last {windows[-1][1]}\nschedule_sha256 {h}')


def cmd_slot(a):
    root, k = Path(a.root), a.index
    windows, h = schedule(root)
    done = present(root)
    if len(done) != k - 1:
        raise adm.AdmissionError(f'slot {k} requested but {len(done)} slots exist; slots run in order')
    sizing = root / 'sizing'
    gate = json.loads((sizing / 'authorization.json').read_text(encoding='utf8'))
    raw_sha = hashlib.sha256((sizing / 'raw.jsonl').read_bytes()).hexdigest()
    try:
        chk = json.loads((root / 'sizing_check.json').read_text(encoding='utf8'))
    except OSError:
        raise adm.AdmissionError('run `campaign sizing-check ROOT` on this candidate first')
    if not chk.get('passed') or chk.get('counts', {}).get('raw_sha256') != raw_sha:
        raise adm.AdmissionError('sizing gate not passed for this raw archive; no slot may start')
    auth = dict(release_id=f'PRED002-E-{k:02d}', purpose='evaluation', candidate_digest=adm.candidate_digest(),
                not_before_utc=windows[k - 1][0], not_after_utc=windows[k - 1][1], campaign_index=k,
                sizing_release_id=gate['release_id'],
                sizing_raw_sha256=raw_sha,
                schedule_sha256=h, **adm.LIMITS['evaluation'])
    (root / 'auth').mkdir(exist_ok=True)
    path = root / 'auth' / f'slot{k:02d}.json'
    if path.exists():  # C6 (B1): reuse only an identical authorization; never overwrite evidence
        try:
            existing = json.loads(path.read_text(encoding='utf8'))
        except ValueError:
            existing = None
        if existing != auth:
            diff = sorted(k for k in set(auth) | set(existing or {})
                          if (existing or {}).get(k, object()) != auth.get(k, object()))
            raise adm.AdmissionError(f'existing {path.name} differs from the derived authorization in {diff}; '
                                     'refused, file left unchanged')
    else:
        path.write_text(json.dumps(auth, indent=1), encoding='utf8')
    from pred002.capture import capture
    raise SystemExit(asyncio.run(capture(slot_dir(root, k), path)))


def cmd_missed(a):
    root, k = Path(a.root), a.index
    windows, h = schedule(root)
    if len(present(root)) != k - 1:
        raise adm.AdmissionError('slots are marked in order')
    if time.time_ns() <= adm.utc_ns(windows[k - 1][1]):
        raise adm.AdmissionError(f'slot {k} window has not ended; it cannot be marked missed yet')
    d = slot_dir(root, k)
    d.mkdir()
    (d / 'missed.json').write_text(json.dumps(dict(campaign_index=k, schedule_sha256=h)), encoding='utf8')
    print(f'slot {k} marked missed (counts with zero rows; never replaced)')


def cmd_progress(a):
    from pred002.evaluate import admit, eligible, MIN_TRAIN, MIN_TEST
    root = Path(a.root)
    dirs = present(root)
    sessions = admit(root / 'schedule.json', dirs, upto=len(dirs)) if dirs else []
    half = adm.N_EVAL // 2
    report, cum = [], dict(train=0, holdout=0)
    for k, (d, rows) in enumerate(zip(dirs, sessions), 1):
        item = dict(slot=k, status='missed' if (d / 'missed.json').exists() else 'captured')
        if item['status'] == 'captured':
            summ = json.loads((d / 'summary.json').read_text(encoding='utf8')) if (d / 'summary.json').exists() else {}
            item.update(stop=summ.get('stop'), frames=summ.get('stats', {}).get('frames'),
                        raw_sha256=hashlib.sha256((d / 'raw.jsonl').read_bytes()).hexdigest())
        for s in ('BTC-USD', 'ETH-USD', 'SOL-USD'):
            rr = [r for r in rows if r['symbol'] == s]
            item[s] = dict(decision_rows=len(rr), valid=sum(r['valid'] == 'True' for r in rr),
                           eligible=sum(eligible(r) for r in rr))
        n = sum(item[s]['eligible'] for s in ('BTC-USD', 'ETH-USD', 'SOL-USD'))
        cum['train' if k <= half else 'holdout'] += n
        item['eligible_total'] = n
        report.append(item)
        print(f"slot {k:02d} {item['status']:8s} stop={item.get('stop')} eligible={n}")
    out = dict(slots_done=len(dirs), slots_total=adm.N_EVAL, cumulative_eligible=cum,
               required=dict(train=MIN_TRAIN, holdout=MIN_TEST), slots=report,
               note='integrity and counts only; no features, returns or model output')
    (root / 'progress.json').write_text(json.dumps(out, indent=1), encoding='utf8')
    print(f"cumulative eligible: training {cum['train']}/{MIN_TRAIN}, holdout {cum['holdout']}/{MIN_TEST}; "
          f"{len(dirs)}/{adm.N_EVAL} slots done")


def cmd_evaluate(a):
    from pred002.evaluate import admit, evaluate, refuse_if_held
    refuse_if_held()
    root = Path(a.root)
    dirs = present(root)
    print(json.dumps(evaluate(admit(root / 'schedule.json', dirs)), indent=1, default=str))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    for name in ('sizing', 'sizing-check', 'schedule', 'slot', 'missed', 'progress', 'evaluate'):
        q = sub.add_parser(name)
        q.add_argument('root')
        if name == 'sizing':
            q.add_argument('--release-id', required=True)
            q.add_argument('--start-utc', required=True)
        if name in ('slot', 'missed'):
            q.add_argument('--index', type=int, required=True)
    a = p.parse_args()
    try:
        globals()['cmd_' + a.cmd.replace('-', '_')](a)
    except (adm.AdmissionError, OSError, KeyError, ValueError) as exc:
        raise SystemExit(f'refused: {exc}')
