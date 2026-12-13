"""PRED-002-I offline tests. Every frame here is SYNTHETIC, not recorded Coinbase evidence.
Run from repo root:  python -m unittest pred002.test_pred002 -v"""
import asyncio
from decimal import Decimal as D
import io
import json
from pathlib import Path
import tempfile
import unittest

from pred002 import admission as adm
from pred002 import capture as cap
from pred002 import evaluate as ev
from pred002 import replay as rp

SEC = rp.SEC
T0 = 1_800_000_000 * SEC  # on the 30 s decision grid
ACK = dict(type='subscriptions', channels=[dict(name=c, product_ids=list(rp.PRODUCTS))
                                           for c in ('matches', 'heartbeat', 'level2_batch')])


def iso(ns):
    from datetime import datetime, timezone
    s, rem = divmod(ns, SEC)
    return datetime.fromtimestamp(s, timezone.utc).strftime('%Y-%m-%dT%H:%M:%S') + f'.{rem // 1000:06d}Z'


class Tape:
    """Synthetic raw.jsonl builder. Receipt time = venue time + lag."""
    def __init__(self, lag_ms=50):
        self.lines, self.lag = [], lag_ms * 1_000_000

    def add(self, t_ns, body, venue=True, mono_shift=0, recv=None):
        body = dict(body)
        if venue:
            body.setdefault('time', iso(t_ns))
        utc = recv if recv is not None else t_ns + (self.lag if venue else 0)
        self.lines.append(json.dumps(dict(ord=len(self.lines), session='s', utc_ns=utc,
                                          mono_ns=utc - 10 * SEC + mono_shift, body=json.dumps(body))).encode())
        return self

    def ack(self, t):
        return self.add(t, ACK, venue=False)

    def snap(self, t, bids, asks, sym='BTC-USD'):
        return self.add(t, dict(type='snapshot', product_id=sym, bids=bids, asks=asks), venue=False)

    def upd(self, t, changes, sym='BTC-USD'):
        return self.add(t, dict(type='l2update', product_id=sym, changes=changes))

    def hb(self, t, tid, sym='BTC-USD'):
        return self.add(t, dict(type='heartbeat', product_id=sym, last_trade_id=tid))

    def match(self, t, tid, side, price, size, sym='BTC-USD', recv=None):
        return self.add(t, dict(type='match', product_id=sym, trade_id=tid, side=side, price=price, size=size), recv=recv)

    def replay(self):
        r = rp.Replay()
        for line in self.lines:
            r.feed(line)
        if r.prev:
            r.snapshot_grid(r.prev[2])
        r.finish()
        return r


BOOK = ([['99.99', '3'], ['99.98', '5']], [['100.01', '2'], ['100.02', '4']])


def base(t=T0 - 3 * SEC):
    return Tape().ack(t).snap(t + SEC, *BOOK).hb(t + 2 * SEC, 10)


class Book(unittest.TestCase):
    def test_absolute_sizes_zero_deletes_and_valid_after_heartbeat_only(self):
        tape = Tape().ack(T0).snap(T0 + SEC, *BOOK)
        q = tape.replay().p['BTC-USD']
        self.assertEqual(q.state, 'awaiting_heartbeat')
        tape.hb(T0 + 2 * SEC, 10).upd(T0 + 3 * SEC, [['buy', '99.99', '7'], ['sell', '100.01', '0'], ['buy', '99.97', '1']])
        q = tape.replay().p['BTC-USD']
        self.assertEqual(q.state, 'valid')
        self.assertEqual(q.side['bid'], {D('99.99'): D('7'), D('99.98'): D('5'), D('99.97'): D('1')})
        self.assertEqual(q.px['ask'], [D('100.02')])

    def test_update_before_snapshot_is_missing_init(self):
        q = Tape().ack(T0).upd(T0 + SEC, [['buy', '99.99', '1']]).replay().p['BTC-USD']
        self.assertEqual((q.state, q.reason), ('invalid', 'missing_init'))

    def test_validate_after_whole_batch_not_per_change(self):
        q = base().upd(T0, [['buy', '100.05', '1'], ['buy', '100.05', '0']]).replay().p['BTC-USD']
        self.assertEqual(q.state, 'valid')  # transiently crossed inside batch only

    def test_crossed_book_invalidates_and_needs_snapshot_then_heartbeat(self):
        tape = base().upd(T0, [['buy', '100.05', '1']])
        q = tape.replay().p['BTC-USD']
        self.assertEqual(q.events[-1]['reason'], 'empty_or_crossed_book')
        tape.upd(T0 + SEC, [['buy', '100.05', '0']])  # ignored: book unknown
        self.assertEqual(tape.replay().p['BTC-USD'].state, 'invalid')
        tape.snap(T0 + 2 * SEC, *BOOK)
        self.assertEqual(tape.replay().p['BTC-USD'].state, 'awaiting_heartbeat')
        tape.hb(T0 + 3 * SEC, 10)
        q = tape.replay().p['BTC-USD']
        self.assertEqual((q.state, q.epoch), ('valid', 2))

    def test_malformed_updates_invalidate(self):
        for bad in ([['buy', '99.99', '-1']], [['hold', '99.99', '1']], [['buy', 'nan', '1']], [['buy', 99.99, '1']]):
            q = base().upd(T0, bad).replay().p['BTC-USD']
            self.assertEqual(q.events[-1]['reason'], 'malformed_l2update', bad)

    def test_snapshot_replaces_never_merges(self):
        q = base().snap(T0, [['50', '1']], [['51', '1']]).replay().p['BTC-USD']
        self.assertEqual((q.px['bid'], q.px['ask'], q.epoch), ([D('50')], [D('51')], 2))

    def test_duplicate_level_snapshot_rejected(self):
        q = Tape().ack(T0).snap(T0, [['1', '1'], ['1', '2']], [['2', '1']]).replay().p['BTC-USD']
        self.assertEqual(q.events[-1]['reason'], 'malformed_snapshot')


class Liquidity(unittest.TestCase):
    def test_executions_vs_inferred_cancellation(self):
        # bid 99.99: 3 -> 1. One unit traded (maker buy), so 1 attributed, 1 inferred cancel.
        tape = (base().upd(T0, [['buy', '99.98', '6']])
                .match(T0 + SEC // 2, 11, 'buy', '99.99', '1')
                .upd(T0 + SEC, [['buy', '99.99', '1']])
                .upd(T0 + 2 * SEC, [['sell', '100.03', '1']]))  # finalizes previous batch
        c = tape.replay().p['BTC-USD'].cum
        self.assertEqual(c['exec_attributed'], D('99.99'))
        self.assertEqual(c['cancel_inferred'], D('99.99'))
        self.assertEqual(c['bid_depl'], D('199.98'))  # net depletion includes the execution
        self.assertEqual(c['bid_add'], D('99.98'))
        self.assertEqual(c['depl_ambiguous'], 0)

    def test_classification_waits_for_next_batch(self):
        tape = (base().upd(T0, [['buy', '99.98', '6']]).match(T0 + SEC // 2, 11, 'buy', '99.99', '1')
                .upd(T0 + SEC, [['buy', '99.99', '1']]))
        c = tape.replay().p['BTC-USD'].cum
        self.assertEqual((c['exec_attributed'], c['cancel_inferred']), (0, 0))

    def test_boundary_tie_and_late_match_are_ambiguous(self):
        tie = (base().upd(T0, [['buy', '99.98', '6']]).match(T0 + SEC, 11, 'buy', '99.99', '1')
               .upd(T0 + SEC, [['buy', '99.99', '1']]).upd(T0 + 2 * SEC, [['sell', '100.03', '1']]))
        c = tie.replay().p['BTC-USD'].cum
        self.assertEqual((c['depl_ambiguous'], c['exec_attributed'], c['cancel_inferred']), (D('199.98'), 0, 0))
        late = (base().upd(T0, [['buy', '99.98', '6']]).upd(T0 + SEC, [['buy', '99.99', '1']])
                .upd(T0 + 2 * SEC, [['buy', '99.98', '5']])
                .match(T0 + SEC // 2, 11, 'buy', '99.99', '1', recv=T0 + 2 * SEC + SEC // 2)  # venue time in finalized batch
                .upd(T0 + 3 * SEC, [['sell', '100.03', '2']]).upd(T0 + 4 * SEC, [['sell', '100.03', '3']]))
        q = late.replay().p['BTC-USD']
        self.assertEqual(q.tf['late_matches'], 1)
        self.assertEqual(q.cum['cancel_inferred'], D('199.98'))  # finalized before the late frame (no backfill)
        self.assertEqual(q.cum['depl_ambiguous'], D('99.98'))  # next finalized batch flagged ambiguous

    def test_execution_exceeding_depletion_is_masked(self):
        tape = (base().upd(T0, [['buy', '99.98', '6']]).match(T0 + SEC // 2, 11, 'buy', '99.99', '2')
                .upd(T0 + SEC, [['buy', '99.99', '2']]).upd(T0 + 2 * SEC, [['sell', '100.03', '1']]))
        c = tape.replay().p['BTC-USD'].cum
        self.assertEqual(c['depl_ambiguous'], D('99.99'))
        self.assertEqual(c['exec_masked'], D('99.99'))
        self.assertEqual(c['cancel_inferred'], 0)

    def test_migration_separated_from_size_change(self):
        tape = base().upd(T0, [['sell', '100.01', '0']])  # mid moves up by 0.005
        r = tape.replay()
        q = r.p['BTC-USD']
        m0 = (D('99.99') + D('100.01')) / 2
        m1 = q.mid()
        ask_before = D('100.01') * 2 + D('100.02') * 4
        self.assertEqual(q.cum['ask_depl'], D('100.01') * 2)
        self.assertEqual(q.cum['ask_add'] - q.cum['ask_depl'] + q.cum['ask_migr'], q.band_usd('ask', m1) - ask_before)
        self.assertNotEqual(m0, m1)

    def test_band_membership_uses_pre_batch_mid(self):
        tape = (Tape().ack(T0 - 3 * SEC).snap(T0 - 2 * SEC, [['99.99', '1'], ['99.90', '1']], [['100.01', '1']])
                .hb(T0 - SEC, 10)
                .upd(T0, [['sell', '100.01', '0'], ['sell', '100.05', '1'], ['buy', '99.90', '3']]))
        q = tape.replay().p['BTC-USD']
        self.assertEqual(q.cum['bid_add'], D('199.80'))  # 99.90 is inside the band of the pre-batch mid 100.00
        self.assertFalse(q.in_band('bid', D('99.90'), q.mid()))  # but outside the post-batch band

    def test_out_of_band_changes_not_counted(self):
        c = base().upd(T0, [['buy', '90', '100']]).replay().p['BTC-USD'].cum
        self.assertEqual(c['bid_add'], 0)

    def test_refill_completion_and_censoring(self):
        tape = (base().upd(T0, [['buy', '99.99', '1']]).upd(T0 + SEC, [['buy', '99.99', '2']])
                .upd(T0 + 2 * SEC, [['buy', '99.99', '3']]))
        q = tape.replay().p['BTC-USD']
        self.assertEqual(q.refill_stats['completed'], 1)
        self.assertEqual(q.refill_done, [2 * SEC])
        tape2 = base().upd(T0, [['buy', '99.99', '1']]).snap(T0 + SEC, *BOOK)
        self.assertEqual(tape2.replay().p['BTC-USD'].refill_stats['censored'], 1)


class Continuity(unittest.TestCase):
    def test_trade_id_faults_flow_sign_and_last_match_ignored(self):
        tape = (base().match(T0, 11, 'sell', '100.01', '1').match(T0 + 1, 11, 'sell', '100.01', '1')
                .match(T0 + 2, 13, 'buy', '99.99', '2').match(T0 + 3, 12, 'buy', '99.99', '1')
                .add(T0 + 4, dict(type='last_match', product_id='BTC-USD', trade_id=99, side='buy', price='1', size='9'))
                .hb(T0 + SEC, 20))
        q = tape.replay().p['BTC-USD']
        self.assertEqual(q.tf, dict(skipped=1, repeated_or_reversed=2, hb_disagree=1, late_matches=0))
        self.assertEqual(q.cum['buy_usd'], D('100.01'))  # maker sell -> taker buy
        self.assertEqual(q.cum['sell_usd'], D('199.98'))
        self.assertEqual(q.cum['trades'], 2)

    def test_stale_heartbeat_late_frame_clock_and_ordinal_breaks(self):
        q = base().hb(T0 + 10 * SEC, 10).replay().p['BTC-USD']
        self.assertEqual(q.events[-1]['reason'], 'stale_heartbeat')
        t = Tape(lag_ms=6000).ack(T0).snap(T0, *BOOK).hb(T0 + SEC, 10)
        self.assertEqual(t.replay().p['BTC-USD'].events[-1]['reason'], 'late_frame')
        t = base().hb(T0, 10)
        t.add(T0 + SEC, dict(type='heartbeat', product_id='BTC-USD', last_trade_id=10), mono_shift=SEC)
        r = t.replay()
        self.assertEqual(r.global_events[-1]['reason'], 'clock_discontinuity')
        t = base().hb(T0, 10)
        t.lines.pop(-2)
        self.assertEqual(t.replay().global_events[-1]['reason'], 'ordinal_or_session_break')

    def test_incomplete_ack_invalidates_all_rows(self):
        t = Tape().add(T0 - 40 * SEC, dict(type='subscriptions', channels=[dict(name='matches', product_ids=['BTC-USD'])]), venue=False)
        t.snap(T0 - 39 * SEC, *BOOK).hb(T0 - 38 * SEC, 10)
        for k in range(1, 12):
            t.hb(T0 - 38 * SEC + k * 4 * SEC, 10)
        rows = rp.build_rows(t.replay())
        self.assertTrue(rows and all(r['reason'] == 'no_complete_ack' for r in rows))


def session(tail_variant=0, resnap_at=None):
    """~2 minutes of synthetic BTC activity with heartbeats every 2 s."""
    t = Tape().ack(T0 - 40 * SEC).snap(T0 - 39 * SEC, *BOOK).hb(T0 - 38 * SEC, 10)
    tid, k = 10, 0
    for s in range(-36, 120, 2):
        now = T0 + s * SEC
        k += 1
        if resnap_at is not None and s == resnap_at:
            t.snap(now - SEC // 4, *BOOK)
        size = str(3 + (k % 3)) if (s < 31 or not tail_variant) else str(9 - (k % 2))
        t.upd(now, [['buy', '99.99', size], ['sell', '100.01', str(2 + (k % 2))]])
        if k % 3 == 0:
            tid += 1
            t.match(now + SEC // 2, tid, 'sell' if k % 2 else 'buy', '100.01' if k % 2 else '99.99', '0.5')
        t.hb(now + SEC, tid)
    return t


def fifteen_minutes(offset_s):
    """A clean synthetic 900 s evaluation session for all three symbols, starting offset_s after a grid point."""
    t = Tape()
    t0 = T0 + offset_s * SEC
    t.ack(t0)
    for sym in rp.PRODUCTS:
        t.snap(t0 + SEC // 10, *BOOK, sym=sym)
    tid = {s: 10 for s in rp.PRODUCTS}
    k = 0
    for ms in range(500, 900_000, 1000):
        now = t0 + ms * 1_000_000
        k += 1
        for sym in rp.PRODUCTS:
            t.upd(now, [['buy', '99.99', str(3 + k % 7)], ['sell', '100.01', str(2 + k % 11)]], sym=sym)
        for sym in rp.PRODUCTS:  # receipt order stays monotonic
            if k % 2 == 0:
                t.hb(now + 1_000_000, tid[sym], sym=sym)
    return t


class SessionYield(unittest.TestCase):
    def test_fifteen_minute_startup_and_end_losses(self):
        for off in (0, 5, 29):
            rows = rp.build_rows(fifteen_minutes(off).replay())
            btc = [r for r in rows if r['symbol'] == 'BTC-USD']
            elig = [r for r in btc if r['valid'] and r['nli'] is not None and r['ret_30s_bp'] is not None]
            self.assertIn(len(elig), (27, 28), (off, len(elig)))  # 900 s gives 27-28 of 30 decision times
            self.assertGreaterEqual(sum(r['valid'] for r in btc) / len(btc), 0.9)


def sizing_dir(root, mutate=None):
    import hashlib
    t = fifteen_minutes(5)
    lines = list(t.lines)
    if mutate:
        lines = mutate(lines)
    d = Path(root) / 'sizing'
    d.mkdir()
    first = json.loads(lines[0])['utc_ns']
    auth = json.dumps(authorization(start=first - HOUR)).encode()
    raw = b'\n'.join(lines) + b'\n'
    (d / 'raw.jsonl').write_bytes(raw)
    (d / 'authorization.json').write_bytes(auth)
    (d / 'session.json').write_text(json.dumps(dict(session='s', release_id='R-sizing-None', purpose='sizing',
        campaign_index=None, candidate_digest=adm.candidate_digest(),
        authorization_sha256=hashlib.sha256(auth).hexdigest(), start_utc_ns=first - SEC)))
    (d / 'summary.json').write_text(json.dumps(dict(stop='duration', raw_bytes=len(raw),
        stats=dict(frames=len(lines), bytes=len(raw), per_stream={'BTC-USD|l2update': [1, 1, 900]}))))
    return d


SZ1_ACK = ('{"type":"subscriptions","channels":[{"name":"matches","product_ids":["BTC-USD","ETH-USD","SOL-USD"],'
           '"account_ids":null},{"name":"heartbeat","product_ids":["BTC-USD","SOL-USD","ETH-USD"],"account_ids":null},'
           '{"name":"level2_50","product_ids":["BTC-USD","ETH-USD","SOL-USD"],"account_ids":null}]}')


class VenueAck(unittest.TestCase):
    """C4: exact SZ-1 response (founder-recorded) as positive control; refusals retained."""
    def ack_variants(self):
        base = json.loads(SZ1_ACK)
        missing = json.loads(SZ1_ACK)
        missing['channels'][2]['product_ids'] = ['BTC-USD', 'SOL-USD']  # ETH absent from level2_50
        wrong = json.loads(SZ1_ACK)
        wrong['channels'][2]['name'] = 'level2'  # not the observed alias
        ticker = json.loads(SZ1_ACK)
        ticker['channels'][2]['name'] = 'ticker'
        return base, missing, wrong, ticker

    def test_capture_accepts_exact_sz1_response_and_refuses_others(self):
        hb = json.dumps(dict(type='heartbeat', product_id='BTC-USD', last_trade_id=1, time=iso(T0)))
        stop, ws, lines, stats = Capture.run_receive(self, [SZ1_ACK, hb])
        self.assertEqual(stop, 'duration')
        self.assertEqual(len(stats['acks']), 9)
        self.assertEqual(ws.sent['channels'], ['matches', 'heartbeat', 'level2_batch'])  # request unchanged
        self.assertEqual(json.loads(lines[0])['body'], SZ1_ACK)  # archived verbatim
        for v in self.ack_variants()[1:]:
            self.assertEqual(Capture.run_receive(self, [json.dumps(v)])[0], 'incomplete_ack', v['channels'][2])

    def test_replay_accepts_exact_sz1_response_and_refuses_others(self):
        r = rp.Replay()
        r.feed(json.dumps(dict(ord=0, session='s', utc_ns=T0, mono_ns=0, body=SZ1_ACK)).encode())
        self.assertTrue(r.ack_ok)
        for v in self.ack_variants()[1:]:
            r = rp.Replay()
            r.feed(json.dumps(dict(ord=0, session='s', utc_ns=T0, mono_ns=0, body=json.dumps(v))).encode())
            self.assertFalse(r.ack_ok, v['channels'][2])

    def test_alias_is_single_exact_mapping(self):
        self.assertEqual(rp.ACK_ALIASES, {'level2_50': 'level2_batch'})


class SizingEvidence(unittest.TestCase):
    def test_clean_sizing_passes_with_10s_denominator(self):
        from pred002 import campaign as cp
        with tempfile.TemporaryDirectory() as d:
            out = cp.sizing_evidence(sizing_dir(d))
            self.assertTrue(out['passed'], out['checks'])
            v = out['counts']['book_validity_10s']['BTC-USD']
            self.assertGreaterEqual(v['snapshots'], 89)  # 10 s snapshots over 900 s, not 30 decisions
            self.assertEqual(out['counts']['eligible_rows'], 84)
            self.assertNotIn('ret_', json.dumps(out))

    def test_unparseable_body_ordinal_gap_and_bytes_fail(self):
        from pred002 import campaign as cp

        def garble(lines):
            r = json.loads(lines[100])
            r['body'] = '{"type": "l2update", '
            return lines[:100] + [json.dumps(r).encode()] + lines[101:]
        with tempfile.TemporaryDirectory() as d:
            out = cp.sizing_evidence(sizing_dir(d, garble))
            self.assertEqual(out['counts']['unparseable_bodies'], 1)
            self.assertFalse(out['checks']['no_unparseable_bodies'])
            self.assertFalse(out['passed'])
        with tempfile.TemporaryDirectory() as d:
            out = cp.sizing_evidence(sizing_dir(d, lambda ls: ls[:50] + ls[51:]))
            self.assertEqual(out['counts']['ordinal_breaks'], len(fifteen_minutes(5).lines) - 51)
            self.assertFalse(out['checks']['raw_integrity'])
        with tempfile.TemporaryDirectory() as d:
            sd = sizing_dir(d)
            summ = json.loads((sd / 'summary.json').read_text())
            summ['raw_bytes'] += 1
            (sd / 'summary.json').write_text(json.dumps(summ))
            self.assertFalse(cp.sizing_evidence(sd)['checks']['raw_integrity'])

    def test_low_book_validity_fails_on_10s_share(self):
        from pred002 import campaign as cp

        def stall(lines):  # drop all BTC heartbeats after 600 s -> stale book for the last ~5 minutes
            cut = json.loads(lines[0])['utc_ns'] + 600 * SEC
            keep = [x for x in lines if not (json.loads(x)['utc_ns'] > cut and 'heartbeat' in json.loads(x)['body']
                                               and 'BTC-USD' in json.loads(x)['body'])]
            return [json.dumps(dict(json.loads(x), ord=i)).encode() for i, x in enumerate(keep)]
        with tempfile.TemporaryDirectory() as d:
            out = cp.sizing_evidence(sizing_dir(d, stall))
            self.assertFalse(out['checks']['book_valid_95pct_of_10s_snapshots'])


class SlotAuthorizationReuse(unittest.TestCase):
    """C6 (Codex C5-V B1): an existing auth/slotKK.json is reused only if identical to the derived one."""
    def ready_root(self, d, clock_offset=10 * 60 * SEC):
        from pred002 import campaign as cp
        import time
        lo = time.time_ns() - clock_offset  # clock inside slot 1
        slots = [dict(index=i, not_before_utc=iso_z(lo + (i - 1) * 10 * HOUR), not_after_utc=iso_z(lo + (i - 1) * 10 * HOUR + HOUR))
                 for i in range(1, adm.N_EVAL + 1)]
        write_schedule(d, slots)
        sizing_dir(d)
        out = cp.sizing_evidence(Path(d) / 'sizing')
        (Path(d) / 'sizing_check.json').write_text(json.dumps(out))
        return cp

    def run_slot(self, cp, d):
        from unittest.mock import patch
        calls = []

        async def stub(out, auth_path):  # real admission, stops before any connection
            from pred002 import capture as cap
            calls.append(cap.admit(auth_path, out))
            return 0
        with patch('pred002.capture.capture', stub):
            with self.assertRaises(SystemExit) as e:
                cp.cmd_slot(argparse_ns(root=d, index=1))
        return e.exception.code, calls

    def test_exact_reuse_is_admitted(self):
        with tempfile.TemporaryDirectory() as d:
            cp = self.ready_root(d)
            code, calls = self.run_slot(cp, d)  # first call writes auth/slot01.json
            self.assertEqual((code, len(calls)), (0, 1))
            before = (Path(d) / 'auth' / 'slot01.json').read_bytes()
            code, calls = self.run_slot(cp, d)  # identical file reused
            self.assertEqual((code, len(calls)), (0, 1))
            self.assertEqual((Path(d) / 'auth' / 'slot01.json').read_bytes(), before)

    def test_schedule_or_sizing_hash_mismatch_refused_before_connection(self):
        from unittest.mock import patch
        for key in ('schedule_sha256', 'sizing_raw_sha256'):
            with tempfile.TemporaryDirectory() as d, self.subTest(key):
                cp = self.ready_root(d)
                self.run_slot(cp, d)
                path = Path(d) / 'auth' / 'slot01.json'
                a = json.loads(path.read_text())
                a[key] = '9' * 64  # well-formed but stale
                path.write_text(json.dumps(a, indent=1))
                tampered = path.read_bytes()
                called = []

                async def stub(out, auth_path):
                    called.append(1)
                    return 0
                with patch('pred002.capture.capture', stub):
                    with self.assertRaisesRegex(adm.AdmissionError, key):
                        cp.cmd_slot(argparse_ns(root=d, index=1))
                self.assertEqual(called, [])  # refused before capture/connection
                self.assertEqual(path.read_bytes(), tampered)  # evidence not overwritten
                self.assertFalse((Path(d) / 'slot01').exists())


class Holds(unittest.TestCase):
    def test_hold_ts1_resolved_and_no_hold_open(self):
        self.assertEqual(ev.PRE_EVALUATION_HOLDS, ())
        ev.refuse_if_held()  # no exception

    def test_exclusive_receipt_cutoff_is_the_adopted_convention(self):
        # Frame received exactly at grid time T0 is excluded from the T0 snapshot and included in T0+10 s.
        t = base(T0 - 3 * SEC)
        t.add(T0, dict(type='l2update', product_id='BTC-USD', changes=[['buy', '99.99', '9']]), recv=T0)
        t.hb(T0 + SEC, 10).hb(T0 + 4 * SEC, 10).hb(T0 + 8 * SEC, 10).hb(T0 + 11 * SEC, 10)
        r = t.replay()
        self.assertEqual(r.snaps['BTC-USD'][T0]['cum']['bid_add'], 0)
        self.assertEqual(r.snaps['BTC-USD'][T0 + 10 * SEC]['cum']['bid_add'], D('99.99') * 6)


class SizingCompatibility(unittest.TestCase):
    OLD = '4eb39e69ffebbc59c8691cbbb29b1a1fbe727385cdc64b2d37f5bacc171d0f2f'

    def test_pins_match_this_candidate(self):
        self.assertTrue(adm.sizing_compatible(self.OLD))  # capture.py and replay.py byte-identical to C4
        self.assertNotEqual(adm.candidate_digest(), self.OLD)

    def test_old_sizing_evidence_accepted_only_for_sizing_evidence(self):
        now = FREEZE + 2 * HOUR
        old = json.dumps(authorization(start=FREEZE + HOUR, candidate_digest=self.OLD)).encode()
        self.assertEqual(adm.check_authorization(old, now, sizing_evidence=True)['purpose'], 'sizing')
        with self.assertRaisesRegex(adm.AdmissionError, 'different candidate'):
            adm.check_authorization(old, now)  # new captures: current digest only
        ev_old = json.dumps(authorization('evaluation', 1, start=FREEZE + HOUR, candidate_digest=self.OLD)).encode()
        with self.assertRaisesRegex(adm.AdmissionError, 'different candidate'):
            adm.check_authorization(ev_old, now, sizing_evidence=True)
        unknown = json.dumps(authorization(start=FREEZE + HOUR, candidate_digest='e' * 64)).encode()
        with self.assertRaisesRegex(adm.AdmissionError, 'different candidate'):
            adm.check_authorization(unknown, now, sizing_evidence=True)

    def test_pin_mismatch_revokes_compatibility(self):
        from unittest.mock import patch
        bad = {self.OLD: dict(adm.COMPATIBLE_SIZING[self.OLD], **{'replay.py': '0' * 64})}
        with patch.object(adm, 'COMPATIBLE_SIZING', bad):
            self.assertFalse(adm.sizing_compatible(self.OLD))

    def test_sizing_check_accepts_c4_bound_sizing_session(self):
        from pred002 import campaign as cp
        import hashlib
        with tempfile.TemporaryDirectory() as d:
            sd = sizing_dir(d)
            a = json.loads((sd / 'authorization.json').read_text())
            a['candidate_digest'] = self.OLD
            (sd / 'authorization.json').write_text(json.dumps(a))
            meta = json.loads((sd / 'session.json').read_text())
            meta['authorization_sha256'] = hashlib.sha256((sd / 'authorization.json').read_bytes()).hexdigest()
            (sd / 'session.json').write_text(json.dumps(meta))
            self.assertTrue(cp.sizing_evidence(sd)['passed'])

    def test_slot_refused_without_passed_sizing_check_for_this_raw(self):
        from pred002 import campaign as cp
        with tempfile.TemporaryDirectory() as d:
            write_schedule(d)
            sizing_dir(d)
            with self.assertRaisesRegex(adm.AdmissionError, 'sizing-check'):
                cp.cmd_slot(argparse_ns(root=d, index=1))
            out = cp.sizing_evidence(Path(d) / 'sizing')
            for passed, sha in ((False, out['counts']['raw_sha256']), (True, 'f' * 64)):
                (Path(d) / 'sizing_check.json').write_text(json.dumps(dict(passed=passed, counts=dict(raw_sha256=sha))))
                with self.assertRaisesRegex(adm.AdmissionError, 'sizing gate not passed'):
                    cp.cmd_slot(argparse_ns(root=d, index=1))
            self.assertFalse((Path(d) / 'slot01').exists())


class Causality(unittest.TestCase):
    def test_features_at_t_ignore_frames_received_after_t(self):
        a, b = rp.build_rows(session(0).replay()), rp.build_rows(session(1).replay())
        feats = ('mom_bp', 'flow', 'nli', 'depth_imb', 'bid_add', 'bid_depl', 'trades', 'valid')
        ra = {r['utc_ns']: r for r in a if r['symbol'] == 'BTC-USD'}
        rb = {r['utc_ns']: r for r in b if r['symbol'] == 'BTC-USD'}
        self.assertTrue(ra[T0]['valid'] and ra[T0 + 30 * SEC]['valid'])
        for k in feats:  # tape differs only from T0+31 s: features at T0 and T0+30 s must match
            self.assertEqual(ra[T0][k], rb[T0][k], k)
            self.assertEqual(ra[T0 + 30 * SEC][k], rb[T0 + 30 * SEC][k], k)
        self.assertNotEqual(ra[T0 + 60 * SEC]['bid_add'], rb[T0 + 60 * SEC]['bid_add'])

    def test_outcome_requires_same_epoch(self):
        t = session(0, resnap_at=44)  # epoch change inside T0+30 s outcome window
        rows = {r['utc_ns']: r for r in rp.build_rows(t.replay()) if r['symbol'] == 'BTC-USD'}
        self.assertIsNone(rows[T0 + 30 * SEC]['ret_30s_bp'])

    def test_deterministic_outputs(self):
        with tempfile.TemporaryDirectory() as d:
            raw = Path(d) / 'raw.jsonl'
            raw.write_bytes(b'\n'.join(session(0).lines) + b'\n')
            h1, h2 = rp.run(raw, Path(d) / 'a'), rp.run(raw, Path(d) / 'b')
            self.assertEqual(h1, h2)
            summary = json.loads((Path(d) / 'a' / 'summary.json').read_text())
            self.assertTrue(summary['acks_complete'])
            self.assertGreater(summary['products']['BTC-USD']['primary_eligible_rows'], 0)

    def test_ratio_zero_denominator(self):
        self.assertIsNone(rp.ratio(D(0), D(0)))


def synthetic_sessions(effect, seed, n_sessions=adm.N_EVAL, per=28):
    import random
    rnd = random.Random(seed)
    out = []
    for k in range(n_sessions):
        rows = []
        for i in range(per):
            for s in ev.SYMS:
                mom, flow, nli = rnd.gauss(0, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)
                ret = 0.2 * mom + effect * nli + rnd.gauss(0, 1)
                rows.append(dict(symbol=s, utc_ns=str(T0 + (k * per + i) * 30 * SEC), valid='True',
                                 mom_bp=repr(mom), flow=repr(flow), nli=repr(nli), ret_30s_bp=repr(ret)))
        out.append(rows)
    return out


class Evaluate(unittest.TestCase):
    def test_accepts_planted_effect_rejects_null(self):
        self.assertTrue(ev.evaluate(synthetic_sessions(0.5, 1))['accepted'])
        null = ev.evaluate(synthetic_sessions(0.0, 2))
        self.assertFalse(null['accepted'])
        self.assertTrue(null['checks']['sample']['pass_'])

    def test_wrong_sign_and_small_sample_fail(self):
        r = ev.evaluate(synthetic_sessions(-0.5, 3))
        self.assertFalse(r['checks']['A1_sign']['pass_'])
        self.assertFalse(r['accepted'])
        small = ev.evaluate(synthetic_sessions(0.5, 4, per=15))  # 1125 rows per half < 1500
        self.assertFalse(small['checks']['sample']['pass_'])
        self.assertFalse(small['accepted'])

    def test_low_coverage_fails(self):
        ss = synthetic_sessions(0.5, 5)
        for sess in ss[:25]:  # SOL coverage -> 50%
            for r in sess:
                if r['symbol'] == 'SOL-USD':
                    r['valid'] = 'False'
        r = ev.evaluate(ss)  # SOL has no training rows: not evaluable, not accepted, no crash
        self.assertFalse(r['checks']['coverage']['pass_'])
        self.assertFalse(r['accepted'])

    def test_newey_west_never_crosses_sessions(self):
        blocks = [[1.0, 3.0], [2.0, 6.0]]
        mu, n = 3.0, 4
        var = sum((x - mu) ** 2 for b in blocks for x in b) / n
        var += 2 * 0.8 * ((1 - mu) * (3 - mu) + (2 - mu) * (6 - mu)) / n  # lag 1 within blocks only (Bartlett, L=4)
        self.assertAlmostEqual(ev.nw_tstat(blocks, 4), mu / (var / n) ** 0.5)
        self.assertNotAlmostEqual(ev.nw_tstat(blocks, 4), ev.nw_tstat([[1.0, 3.0, 2.0, 6.0]], 4))

    def test_loss_differentials_grouped_by_session(self):
        byt = {(1, 60): 4.0, (0, 30): 1.0, (1, 30): 3.0, (0, 60): 2.0}
        self.assertEqual(ev.session_blocks(byt), [[1.0, 2.0], [3.0, 4.0]])

    def test_solver(self):
        self.assertEqual([round(x, 9) for x in ev.solve([[2.0, 1.0], [1.0, 3.0]], [3.0, 5.0])], [0.8, 1.4])


FREEZE = adm.utc_ns(adm.EVAL_NOT_BEFORE)
HOUR = 3600 * SEC


def iso_z(ns):
    return iso(ns)


def slot_window(i):
    lo = FREEZE + i * 10 * HOUR
    return iso_z(lo), iso_z(lo + HOUR)


def write_schedule(root, slots=None):
    import hashlib
    body = dict(campaign='PRED-002-I-C2', slots=slots or [
        dict(index=i, not_before_utc=slot_window(i)[0], not_after_utc=slot_window(i)[1])
        for i in range(1, adm.N_EVAL + 1)])
    path = Path(root) / 'schedule.json'
    path.write_text(json.dumps(body))
    return path, hashlib.sha256(path.read_bytes()).hexdigest()


def authorization(purpose='sizing', index=None, start=None, now=False, schedule_sha='c' * 64, **over):
    import time
    lo = (time.time_ns() - HOUR) if now else (start if start is not None else FREEZE + HOUR)
    a = dict(release_id=f'R-{purpose}-{index}', purpose=purpose, candidate_digest=adm.candidate_digest(),
             not_before_utc=iso_z(lo), not_after_utc=iso_z(lo + 2 * HOUR), campaign_index=index,
             sizing_release_id=None, sizing_raw_sha256=None, schedule_sha256=None, **adm.LIMITS[purpose])
    if purpose == 'evaluation':
        a.update(sizing_release_id='R-size', sizing_raw_sha256='a' * 64, schedule_sha256=schedule_sha)
        if index is not None and start is None:
            a['not_before_utc'], a['not_after_utc'] = slot_window(index)
    a.update(over)
    return a


def make_session(root, index, sched_hash='c' * 64, purpose='evaluation', name=None, span=2 * SEC, **over):
    import hashlib
    d = Path(root) / (name or f'slot{index:02d}')
    d.mkdir()
    a = authorization(purpose, index if purpose == 'evaluation' else None, schedule_sha=sched_hash,
                      **({} if purpose == 'evaluation' else dict(start=FREEZE + index * 10 * HOUR)), **over)
    auth = json.dumps(a).encode()
    start = adm.utc_ns(a['not_before_utc']) + 60 * SEC
    sid = f'sess{index}{name or ""}'
    (d / 'authorization.json').write_bytes(auth)
    (d / 'session.json').write_text(json.dumps(dict(
        session=sid, release_id=a['release_id'], purpose=purpose, campaign_index=a['campaign_index'],
        candidate_digest=adm.candidate_digest(), authorization_sha256=hashlib.sha256(auth).hexdigest(),
        start_utc_ns=start)))
    times = (start, start + span // 2, start + span)
    lines = [json.dumps(dict(ord=k, session=sid, utc_ns=t, mono_ns=t - FREEZE,
                             body=json.dumps(dict(type='heartbeat', product_id='BTC-USD', last_trade_id=1,
                                                  time=iso(t))))) for k, t in enumerate(times)]
    (d / 'raw.jsonl').write_text('\n'.join(lines) + '\n')
    (d / 'summary.json').write_text(json.dumps(dict(stop='duration', stats=dict(frames=3))))
    return d


class Admission(unittest.TestCase):
    def test_authorization_rules(self):
        now = FREEZE + 2 * HOUR
        ok = lambda **o: adm.check_authorization(json.dumps(authorization(start=FREEZE + HOUR, **o)).encode(), now)
        self.assertEqual(ok()['purpose'], 'sizing')
        self.assertEqual(adm.LIMITS['sizing'], dict(seconds=900, frames=500_000, bytes=1 << 30))  # unchanged
        e = authorization('evaluation', 1, start=FREEZE + HOUR)
        self.assertEqual(adm.check_authorization(json.dumps(e).encode(), now)['campaign_index'], 1)
        bad = [dict(seconds=1000), dict(frames=1), dict(bytes=1 << 31), dict(candidate_digest='0' * 64),
               dict(campaign_index=1), dict(release_id='bad id'), dict(purpose='live'), dict(schedule_sha256='c' * 64)]
        for o in bad:
            with self.assertRaises((adm.AdmissionError, KeyError), msg=o):
                ok(**o)
        extra = dict(authorization(start=FREEZE + HOUR), note='x')
        for body, at in ((extra, now), (authorization(start=FREEZE + HOUR), now + 3 * HOUR),
                         (dict(e, campaign_index=51), now), (dict(e, sizing_raw_sha256='xyz'), now),
                         (dict(e, schedule_sha256=None), now),
                         (dict(e, sizing_release_id=e['release_id']), now),
                         (dict(e, seconds=14_400, frames=5_000_000, bytes=8 << 30), now),
                         (authorization('evaluation', 1, start=FREEZE - 3 * HOUR), FREEZE - 2 * HOUR),
                         (dict(e, not_after_utc=iso(FREEZE + 30 * HOUR)), now)):
            with self.assertRaises(adm.AdmissionError, msg=body):
                adm.check_authorization(json.dumps(body).encode(), at)

    def test_schedule_rules(self):
        with tempfile.TemporaryDirectory() as d:
            path, _ = write_schedule(d)
            self.assertEqual(len(adm.check_schedule(path.read_bytes())), adm.N_EVAL)
            good = json.loads(path.read_text())['slots']
            bad = [good[:-1], good[:1] + good[2:] + good[1:2],
                   [dict(good[0], not_after_utc=iso_z(adm.utc_ns(good[0]['not_before_utc']) + 3 * HOUR))] + good[1:],
                   [good[0], dict(good[1], not_before_utc=iso_z(adm.utc_ns(good[0]['not_after_utc']) + 60 * SEC),
                                  not_after_utc=iso_z(adm.utc_ns(good[0]['not_after_utc']) + HOUR))] + good[2:],
                   [dict(good[0], not_before_utc=iso_z(FREEZE - HOUR), not_after_utc=iso_z(FREEZE - 1))] + good[1:]]
            for slots in bad:  # count, order, window length, 15-min spacing, before freeze
                with self.assertRaises(adm.AdmissionError):
                    adm.check_schedule(json.dumps(dict(campaign='PRED-002-I-C2', slots=slots)).encode())

    def campaign(self, root, changes=None):
        changes = changes or {}
        path, h = write_schedule(root)
        return path, [make_session(root, i, **{'sched_hash': h, **changes.get(i, {})}) for i in range(1, adm.N_EVAL + 1)]

    def test_valid_campaign_with_missed_slot_is_admitted(self):
        import shutil
        with tempfile.TemporaryDirectory() as d:
            sched, ds = self.campaign(d)
            shutil.rmtree(ds[4])
            ds[4].mkdir()
            (ds[4] / 'missed.json').write_text(json.dumps(dict(campaign_index=5, schedule_sha256=write_schedule(d)[1])))
            out = ev.admit(sched, ds)
            self.assertEqual((len(out), out[4]), (adm.N_EVAL, []))

    def test_rejections(self):
        cases = {
            'too few': lambda ds: ds[:-1],
            'misordered': lambda ds: [ds[1], ds[0]] + ds[2:],
            'duplicate directory': lambda ds: ds[:-1] + [ds[0]],
        }
        for name, f in cases.items():
            with tempfile.TemporaryDirectory() as d, self.subTest(name):
                sched, ds = self.campaign(d)
                with self.assertRaises(adm.AdmissionError):
                    ev.admit(sched, f(ds))

    def test_schedule_binding_window_and_missed_marker(self):
        with tempfile.TemporaryDirectory() as d:  # authorization cites another schedule
            sched, ds = self.campaign(d, {7: dict(sched_hash='d' * 64)})
            with self.assertRaisesRegex(adm.AdmissionError, 'different schedule'):
                ev.admit(sched, ds)
        with tempfile.TemporaryDirectory() as d:  # window shifted off its scheduled slot
            lo = FREEZE + 7 * 10 * HOUR + 60 * SEC
            sched, ds = self.campaign(d, {7: dict(not_before_utc=iso_z(lo), not_after_utc=iso_z(lo + HOUR))})
            with self.assertRaisesRegex(adm.AdmissionError, 'differs from scheduled slot'):
                ev.admit(sched, ds)
        with tempfile.TemporaryDirectory() as d:  # missed marker for the wrong slot
            import shutil
            sched, ds = self.campaign(d)
            shutil.rmtree(ds[4])
            ds[4].mkdir()
            (ds[4] / 'missed.json').write_text(json.dumps(dict(campaign_index=6, schedule_sha256=write_schedule(d)[1])))
            with self.assertRaisesRegex(adm.AdmissionError, 'does not match slot'):
                ev.admit(sched, ds)
        with tempfile.TemporaryDirectory() as d:  # captured slot cannot also be marked missed
            sched, ds = self.campaign(d)
            (ds[3] / 'missed.json').write_text(json.dumps(dict(campaign_index=4, schedule_sha256=write_schedule(d)[1])))
            with self.assertRaisesRegex(adm.AdmissionError, 'cannot be marked missed'):
                ev.admit(sched, ds)

    def test_index_order_must_match_time_order(self):
        with tempfile.TemporaryDirectory() as d:  # slot 2 session placed in position 1 and vice versa
            sched, ds = self.campaign(d)
            with self.assertRaisesRegex(adm.AdmissionError, 'campaign_index'):
                ev.admit(sched, [ds[1], ds[0]] + ds[2:])

    def test_duplicate_copy_overlap_sizing_and_gate(self):
        import shutil, hashlib
        with tempfile.TemporaryDirectory() as d:
            sched, ds = self.campaign(d)
            copy = Path(d) / 'copy'
            shutil.copytree(ds[0], copy)
            meta = json.loads((copy / 'session.json').read_text())
            auth = json.loads((copy / 'authorization.json').read_text())
            auth['campaign_index'] = meta['campaign_index'] = 2
            auth['not_before_utc'], auth['not_after_utc'] = slot_window(2)
            (copy / 'authorization.json').write_text(json.dumps(auth))
            meta['authorization_sha256'] = hashlib.sha256((copy / 'authorization.json').read_bytes()).hexdigest()
            meta['release_id'] = auth['release_id']
            (copy / 'session.json').write_text(json.dumps(meta))
            with self.assertRaisesRegex(adm.AdmissionError, 'duplicate|overlaps|precede|outside authorization window'):
                ev.admit(sched, [ds[0], copy] + ds[2:])
        with tempfile.TemporaryDirectory() as d:  # slot 1 raw runs into slot 2
            sched, ds = self.campaign(d, {1: dict(span=20 * HOUR)})
            with self.assertRaisesRegex(adm.AdmissionError, 'overlaps'):
                ev.admit(sched, ds)
        with tempfile.TemporaryDirectory() as d:
            sched, ds = self.campaign(d)
            sz = make_session(d, 60, purpose='sizing', name='sz')
            with self.assertRaisesRegex(adm.AdmissionError, 'sizing'):
                ev.admit(sched, ds[:-1] + [sz])
        with tempfile.TemporaryDirectory() as d:
            sched, ds = self.campaign(d, {3: dict(sizing_raw_sha256='b' * 64)})
            with self.assertRaisesRegex(adm.AdmissionError, 'sizing gates'):
                ev.admit(sched, ds)
        with tempfile.TemporaryDirectory() as d:
            sched, ds = self.campaign(d)
            (ds[2] / 'authorization.json').write_text((ds[2] / 'authorization.json').read_text() + ' ')
            with self.assertRaisesRegex(adm.AdmissionError, 'does not match'):
                ev.admit(sched, ds)

    def test_progress_reports_counts_only_and_slots_run_in_order(self):
        import contextlib
        from pred002 import campaign as cp
        with tempfile.TemporaryDirectory() as d:
            sched, h = write_schedule(d)
            for i in (1, 2, 3):
                make_session(d, i, h)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                cp.cmd_progress(argparse_ns(root=d))
            prog = json.loads((Path(d) / 'progress.json').read_text())
            self.assertEqual(prog['slots_done'], 3)
            text = json.dumps(prog) + buf.getvalue()
            for forbidden in ('ret_', 'nli', 'mom_bp', 'flow', 'coef', 'depth_imb'):
                self.assertNotIn(forbidden, text)
            with self.assertRaisesRegex(adm.AdmissionError, 'in order'):
                cp.cmd_slot(argparse_ns(root=d, index=5))
            with self.assertRaisesRegex(adm.AdmissionError, 'in order'):
                cp.cmd_missed(argparse_ns(root=d, index=5))
            make_session(d, 5, h)  # gap at slot 4
            with self.assertRaisesRegex(adm.AdmissionError, 'contiguous'):
                cp.present(d)

    def test_missed_only_after_window(self):
        from pred002 import campaign as cp
        import time
        with tempfile.TemporaryDirectory() as d:
            lo = time.time_ns() + HOUR
            slots = [dict(index=i, not_before_utc=iso_z(lo + i * 10 * HOUR), not_after_utc=iso_z(lo + i * 10 * HOUR + HOUR))
                     for i in range(1, adm.N_EVAL + 1)]
            write_schedule(d, slots)
            with self.assertRaisesRegex(adm.AdmissionError, 'has not ended'):
                cp.cmd_missed(argparse_ns(root=d, index=1))


def argparse_ns(**kw):
    import argparse
    return argparse.Namespace(**kw)


class Socket:
    def __init__(self, frames):
        self.frames = list(frames)
        self.receives = 0

    async def send(self, body):
        self.sent = json.loads(body)

    async def recv(self):
        self.receives += 1
        if self.frames:
            return self.frames.pop(0)
        await asyncio.sleep(3600)


class Capture(unittest.TestCase):
    def run_receive(self, frames, limits=(1, 100, 1 << 30)):
        ws, raw, stats = Socket(frames), io.BytesIO(), {}
        stop = asyncio.run(cap.receive(ws, raw, limits, stats, 'sess'))
        return stop, ws, raw.getvalue().splitlines(), stats

    def test_subscription_and_raw_format(self):
        hb = json.dumps(dict(type='heartbeat', product_id='BTC-USD', last_trade_id=1, time=iso(T0)))
        stop, ws, lines, stats = self.run_receive([json.dumps(ACK), hb])
        self.assertEqual(stop, 'duration')
        self.assertEqual(ws.sent, dict(type='subscribe', product_ids=list(cap.PRODUCTS), channels=list(cap.CHANNELS)))
        rec = json.loads(lines[1])
        self.assertEqual(set(rec), {'ord', 'session', 'utc_ns', 'mono_ns', 'body'})
        self.assertEqual((rec['ord'], rec['body']), (1, hb))  # verbatim
        self.assertEqual(len(stats['acks']), 9)

    def test_incomplete_ack_error_and_limits(self):
        partial = dict(type='subscriptions', channels=[dict(name='matches', product_ids=list(cap.PRODUCTS))])
        self.assertEqual(self.run_receive([json.dumps(partial)])[0], 'incomplete_ack')
        self.assertEqual(self.run_receive([json.dumps(dict(type='error', message='x'))])[0], 'venue_error')
        self.assertEqual(self.run_receive([json.dumps(ACK)] * 5, (5, 2, 1 << 30))[0], 'frame_limit')
        self.assertEqual(self.run_receive([json.dumps(ACK)] * 5, (5, 100, cap.RESERVE + 400))[0], 'storage_limit')

    def test_frame_cap_checked_before_next_receive(self):
        # Codex C2-V controls: synthetic two-frame ceiling
        for frames in ([json.dumps(ACK), '{}', '{}'], [json.dumps(ACK), '{}']):
            stop, ws, lines, _ = self.run_receive(frames, (5, 2, 1 << 30))
            self.assertEqual((stop, ws.receives, len(lines)), ('frame_limit', 2, 2), len(frames))

    def test_refusals_before_any_network(self):
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / 'auth.json'
            for body in (b'', b'{}', json.dumps(dict(authorization(), seconds=1000)).encode()):
                bad.write_bytes(body)
                with self.assertRaises(SystemExit):
                    asyncio.run(cap.capture(Path(d) / 'x', bad))
            self.assertFalse((Path(d) / 'x').exists())
            good = Path(d) / 'good.json'
            good.write_text(json.dumps(authorization(now=True)))
            (Path(d) / 'exists').mkdir()
            with self.assertRaises(SystemExit):
                asyncio.run(cap.capture(Path(d) / 'exists', good))
            self.assertEqual(cap.admit(good, Path(d) / 'new')[0]['purpose'], 'sizing')

    def test_capture_output_replays(self):
        frames = [json.dumps(ACK)] + [json.dumps(dict(type='snapshot', product_id='BTC-USD', bids=BOOK[0], asks=BOOK[1]))]
        stop, _, lines, _ = self.run_receive(frames, (0.3, 100, 1 << 30))
        r = rp.Replay()
        for line in lines:
            r.feed(line)
        self.assertTrue(r.ack_ok)
        self.assertEqual(r.p['BTC-USD'].state, 'awaiting_heartbeat')


if __name__ == '__main__':
    unittest.main()
