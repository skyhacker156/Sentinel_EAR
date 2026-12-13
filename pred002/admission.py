"""PRED-002-I-C1 admission rules shared by capture (before any connection) and evaluation.

A capture runs only under an exact founder authorization file bound to this candidate's code
digest and to the fixed limits of its purpose. Sizing and evaluation are separate purposes;
a sizing session is never admissible as evaluation data.
"""
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
CODE = ('admission.py', 'campaign.py', 'capture.py', 'evaluate.py', 'replay.py')
SEC = 1_000_000_000
# Fixed per purpose; the authorization must state exactly these values.
LIMITS = {
    'sizing': dict(seconds=900, frames=500_000, bytes=1 << 30),
    'evaluation': dict(seconds=900, frames=500_000, bytes=1 << 30),  # C2: 15-min attended sessions
}
N_EVAL = 50  # fixed campaign: slots 1-25 training, 26-50 held out; evaluated once, after slot 50
EVAL_NOT_BEFORE = '2026-12-13T00:00:00Z'  # evaluation sessions start after the C1 freeze
# C5: sizing evidence captured under an earlier candidate stays admissible as SIZING EVIDENCE ONLY
# (offline sizing-check and the campaign gate), and only while the acquisition and measurement code
# it ran under is byte-identical here. New captures and every evaluation authorization still need
# the current digest. SZ-2 (raw e12b5c3a...a9ff) was captured under C4.
COMPATIBLE_SIZING = {
    '4eb39e69ffebbc59c8691cbbb29b1a1fbe727385cdc64b2d37f5bacc171d0f2f': {
        'capture.py': '5c635c248d02a2c12005db7b0fc1973869071e613ce6cb41b577f8a0861b7788',
        'replay.py': 'd9b8e6239aaf89e635d7e4d8e17c5ab72dfa3ac364848868cb5f6c37362296c7',
    },
}
MAX_SLOT_NS = 3600 * SEC  # a scheduled slot window (permitted start times) is at most 1 h
MAX_WINDOW_NS = 24 * 3600 * SEC
KEYS = ('release_id', 'purpose', 'candidate_digest', 'seconds', 'frames', 'bytes',
        'not_before_utc', 'not_after_utc', 'campaign_index', 'sizing_release_id', 'sizing_raw_sha256',
        'schedule_sha256')
ID = re.compile(r'[A-Za-z0-9._-]{1,64}')
HEX = re.compile(r'[0-9a-f]{64}')


class AdmissionError(ValueError):
    pass


def utc_ns(s):
    if not isinstance(s, str) or not s.endswith('Z'):
        raise AdmissionError('times must be UTC strings ending in Z')
    dt = datetime.fromisoformat(s[:-1] + '+00:00')
    return int(dt.timestamp()) * SEC + dt.microsecond * 1000


def candidate_digest():
    """Digest of the four code files; CRLF normalized so a Windows checkout binds identically."""
    h = hashlib.sha256()
    for name in CODE:
        body = (HERE / name).read_bytes().replace(b'\r\n', b'\n')
        h.update(name.encode() + b'\0' + hashlib.sha256(body).digest())
    return h.hexdigest()


def file_sha(name):
    return hashlib.sha256((HERE / name).read_bytes().replace(b'\r\n', b'\n')).hexdigest()


def sizing_compatible(digest):
    pins = COMPATIBLE_SIZING.get(digest)
    return pins is not None and all(file_sha(n) == h for n, h in pins.items())


def check_authorization(raw_bytes, at_ns, sizing_evidence=False):
    """Return the parsed authorization or raise AdmissionError. at_ns = time of use.
    sizing_evidence=True (offline sizing-check only) also accepts a sizing authorization bound to a
    COMPATIBLE_SIZING digest whose pinned capture/replay files are byte-identical here."""
    try:
        a = json.loads(raw_bytes)
    except ValueError:
        raise AdmissionError('authorization is not JSON')
    if not isinstance(a, dict) or tuple(sorted(a)) != tuple(sorted(KEYS)):
        raise AdmissionError(f'authorization keys must be exactly {sorted(KEYS)}')
    if not isinstance(a['release_id'], str) or not ID.fullmatch(a['release_id']):
        raise AdmissionError('release_id')
    if a['purpose'] not in LIMITS:
        raise AdmissionError('purpose must be sizing or evaluation')
    if a['candidate_digest'] != candidate_digest() and not (
            sizing_evidence and a['purpose'] == 'sizing' and sizing_compatible(a['candidate_digest'])):
        raise AdmissionError('authorization is bound to a different candidate')
    for k, v in LIMITS[a['purpose']].items():
        if type(a[k]) is not int or a[k] != v:
            raise AdmissionError(f'{k} must equal {v} for {a["purpose"]}')
    lo, hi = utc_ns(a['not_before_utc']), utc_ns(a['not_after_utc'])
    if not lo < hi <= lo + MAX_WINDOW_NS:
        raise AdmissionError('validity window must be positive and at most 24 h')
    if not lo <= at_ns <= hi:
        raise AdmissionError('outside authorization window')
    if a['purpose'] == 'sizing':
        if any(a[k] is not None for k in ('campaign_index', 'sizing_release_id', 'sizing_raw_sha256',
                                           'schedule_sha256')):
            raise AdmissionError('sizing authorization must not carry evaluation fields')
    else:
        if type(a['campaign_index']) is not int or not 1 <= a['campaign_index'] <= N_EVAL:
            raise AdmissionError(f'campaign_index must be 1..{N_EVAL}')
        if not isinstance(a['sizing_release_id'], str) or not ID.fullmatch(a['sizing_release_id']):
            raise AdmissionError('sizing_release_id')
        if a['sizing_release_id'] == a['release_id']:
            raise AdmissionError('evaluation release cannot be its own sizing release')
        if not isinstance(a['sizing_raw_sha256'], str) or not HEX.fullmatch(a['sizing_raw_sha256']):
            raise AdmissionError('sizing_raw_sha256')
        if not isinstance(a['schedule_sha256'], str) or not HEX.fullmatch(a['schedule_sha256']):
            raise AdmissionError('schedule_sha256')
        if lo < utc_ns(EVAL_NOT_BEFORE):
            raise AdmissionError('evaluation window starts before the C1 freeze')
    return a


def check_schedule(raw_bytes):
    """Fixed campaign schedule, written and published before slot 1. Returns slot windows (ns)."""
    try:
        sch = json.loads(raw_bytes)
    except ValueError:
        raise AdmissionError('schedule is not JSON')
    if not isinstance(sch, dict) or sorted(sch) != ['campaign', 'slots'] or sch['campaign'] != 'PRED-002-I-C2':
        raise AdmissionError('schedule must be {"campaign": "PRED-002-I-C2", "slots": [...]}')
    slots = sch['slots']
    if not isinstance(slots, list) or len(slots) != N_EVAL:
        raise AdmissionError(f'schedule must list exactly {N_EVAL} slots')
    out, prev = [], utc_ns(EVAL_NOT_BEFORE)
    for i, s in enumerate(slots, 1):
        if not isinstance(s, dict) or sorted(s) != ['index', 'not_after_utc', 'not_before_utc'] or s['index'] != i:
            raise AdmissionError(f'slot {i}: keys index, not_before_utc, not_after_utc in order')
        lo, hi = utc_ns(s['not_before_utc']), utc_ns(s['not_after_utc'])
        if not lo < hi <= lo + MAX_SLOT_NS:
            raise AdmissionError(f'slot {i}: window must be positive and at most 1 h')
        if lo < prev:
            raise AdmissionError(f'slot {i}: must start after the previous slot ends (and after the freeze)')
        prev = hi + LIMITS['evaluation']['seconds'] * SEC  # a session started at hi may run 15 min
        out.append((s['not_before_utc'], s['not_after_utc']))
    return out
