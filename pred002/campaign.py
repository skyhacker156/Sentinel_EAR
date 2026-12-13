"""PRED-002-I-C2 founder-local campaign commands (run from the repository root).

  python -m pred002.campaign sizing ROOT --release-id ID --start-utc 2026-12-14T15:00:00Z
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
    auth = dict(release_id=f'PRED002-E-{k:02d}', purpose='evaluation', candidate_digest=adm.candidate_digest(),
                not_before_utc=windows[k - 1][0], not_after_utc=windows[k - 1][1], campaign_index=k,
                sizing_release_id=gate['release_id'],
                sizing_raw_sha256=hashlib.sha256((sizing / 'raw.jsonl').read_bytes()).hexdigest(),
                schedule_sha256=h, **adm.LIMITS['evaluation'])
    (root / 'auth').mkdir(exist_ok=True)
    path = root / 'auth' / f'slot{k:02d}.json'
    if not path.exists():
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
    from pred002.evaluate import admit, evaluate
    root = Path(a.root)
    dirs = present(root)
    print(json.dumps(evaluate(admit(root / 'schedule.json', dirs)), indent=1, default=str))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    for name in ('sizing', 'schedule', 'slot', 'missed', 'progress', 'evaluate'):
        q = sub.add_parser(name)
        q.add_argument('root')
        if name == 'sizing':
            q.add_argument('--release-id', required=True)
            q.add_argument('--start-utc', required=True)
        if name in ('slot', 'missed'):
            q.add_argument('--index', type=int, required=True)
    a = p.parse_args()
    try:
        globals()['cmd_' + a.cmd](a)
    except (adm.AdmissionError, OSError, KeyError, ValueError) as exc:
        raise SystemExit(f'refused: {exc}')
