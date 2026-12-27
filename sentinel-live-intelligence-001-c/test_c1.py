"""C1 regression tests: the four blockers in Codex's HOLD 6f7552da. Offline: git runs only against temporary local folders."""
from datetime import datetime, timedelta, timezone
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grant as G
import live as L
import test_live as T

HOLD = '6f7552da29a33ae28b18a242975139eb34641cc1'
NOW = datetime(2026, 12, 28, 15, 0, tzinfo=timezone.utc)


class Storage(T.Base):
    def test_one_definition_everywhere(self):
        self.assertEqual(L.MAX_BYTES, 250_000_000)
        self.assertIn(' 250000000 bytes,', L.TERMS['limits'])
        for name in ('live.py', 'grant.py', 'run_live.ps1', 'RUNBOOK.md'):
            text = (L.HERE / name).read_text('utf-8')
            for old in ('GiB', '1 << 30', '1073741824', '1,073,741,824'):
                self.assertNotIn(old, text, name)

    def test_exact_boundary(self):
        for extra, fits in ((0, True), (-1, False)):
            out = self.root / f'b{extra}'
            out.mkdir()
            size = 4 * len(L.canon(dict(body='x' * 500, n=0)))
            s = L.Store(out, cap=L.RESERVE + size + extra)
            if fits:
                s.record(body='x' * 500)
            else:
                with self.assertRaisesRegex(L.Stop, 'storage_limit'):
                    s.record(body='x' * 500)
            s.close()
            self.assertEqual((out / 'raw.jsonl').stat().st_size > 0, fits)

    def test_closing_entries_cannot_pass_the_hard_limit(self):
        out = self.root / 'h'
        out.mkdir()
        s = L.Store(out, cap=L.TAIL + 100)
        with self.assertRaisesRegex(L.Stop, 'storage_limit'):
            s.record(force=True, body='x' * 200)
        s.close()
        self.assertEqual((out / 'raw.jsonl').stat().st_size, 0)

    def test_overflow_stops_safely_and_every_file_counts(self):
        cap, peak = L.RESERVE + 300_000, [0]
        def key():
            peak[0] = max(peak[0], sum(p.stat().st_size for p in (self.root / 's').iterdir()))
            return ''
        why, _, out, s = self.go([T.market()], cap=cap, key=key)
        d = L.verify(out, cap)
        self.assertEqual((why, d['stop'], d['problems']), ('storage_limit', 'storage_limit', []))
        self.assertTrue(d['checks'][f'All session files within {cap} bytes'])
        self.assertLess(max(peak[0], sum(p.stat().st_size for p in out.iterdir())), cap)

    def test_other_files_in_the_folder_count(self):
        _, _, out, _ = self.go([T.market()], minutes=1)
        (out / 'live.tmp').write_bytes(b'x' * 50_000)
        used = sum(p.stat().st_size for p in out.iterdir() if p.name not in ('report.json', 'report.md', 'SHA256SUMS'))
        self.assertEqual(L.verify(out)['record_and_page_bytes'], used)
        self.assertFalse(L.verify(out, used + L.REPORT_MAX - 1)['checks'][f'All session files within {used + L.REPORT_MAX - 1} bytes'])
        with self.assertRaises(L.Refused):
            L.verify(out, used + 10)

    def test_page_size_is_bounded(self):
        st = L.State()
        st.stop = 'x' * L.PAGE_MAX
        L.page(self.root / 'p.html', st, T.W0, 0)
        self.assertEqual(list(self.root.iterdir()), [])


class Duration(T.Base):
    def recorded(self, out):
        recs = [json.loads(x) for x in (out / 'raw.jsonl').read_text().splitlines()]
        return recs, recs[0]['mono_ns'] + 3600 * L.NS

    def test_codex_3600_05_fixture(self):
        for late in (3600.0, 3600.05, 3603.0):
            with self.subTest(late):
                self.c.m = 0
                self.late(late)

    def late(self, arrives):
        quiet = T.Fake
        class Late(quiet):
            def recv(self, timeout):
                if self.q:
                    return self.q.pop(0)
                if self.c.m < int(3599.90 * L.NS):
                    if int(self.c.m / L.NS) % 20 == 0:
                        self.c.sleep(.1)
                        return T.q('BTCUSD', 100, 101, self.c.m)
                    self.c.sleep(.1)
                    raise TimeoutError
                self.c.m = int(arrives * L.NS)              # Codex's case: a receive that blocks 150 ms across the limit, then delivers
                return T.q('BTCUSD', 1, 2, 10 ** 15)
        with mock.patch.object(T, 'Fake', Late):
            why, d, out, s = self.go([T.market()], name=str(arrives))
        self.assertEqual((len(s.state.minutes), sum(m['seconds'] for m in s.state.minutes), sum(m['connected_s'] for m in s.state.minutes) <= 3600), (60, 3600, True))
        recs, end = self.recorded(out)
        self.assertEqual((why, recs[-1]['event']['kind']), ('duration_expired', 'STOP'))
        self.assertTrue(all(r['mono_ns'] < end for r in recs[:-1]))
        self.assertNotIn('1000000000000000', (out / 'raw.jsonl').read_text())
        self.assertTrue(d['checks']['Nothing recorded after the time limit'] and d['checks']['Ran the full 60 minutes'])
        self.assertEqual((d['minutes_covered'], d['problems'], d['counts'].get('clock_step')), (60, [], None))

    def dialled(self, script):
        """script(call number, clock) stands for connect(). Returns (reason, calls, sockets, folder)."""
        calls, socks = [], []
        def dial(timeout):
            calls.append((self.c.m / L.NS, timeout))
            script(len(calls), self.c)
            socks.append(T.Fake(self.c, T.market()))
            return socks[-1]
        out = self.root / 'd'
        out.mkdir()
        s = L.Session(out, dial, dict(clock_offset_s=0.0), wall=self.c.wall, mono=self.c.mono, sleep=self.c.sleep, echo=lambda x: None)
        return s.run(), calls, socks, out

    def test_connection_that_completes_late_sends_and_records_nothing(self):
        def script(n, c): c.m = 3601 * L.NS
        why, calls, socks, out = self.dialled(script)
        recs, _ = self.recorded(out)
        self.assertEqual((why, len(calls), hasattr(socks[0], 'sent'), socks[0].closed), ('duration_expired', 1, False, True))
        self.assertEqual([r['event']['kind'] for r in recs], ['TICK', 'STOP'])
        self.assertFalse(L.verify(out)['problems'])

    def test_no_new_connection_after_the_limit(self):
        for start in (3598.0, 3599.95):
            def script(n, c):
                c.m = max(c.m, int(start * L.NS))
                c.sleep(1)
                raise ConnectionResetError
            why, calls, _, out = self.dialled(script)
            self.assertEqual(why, 'duration_expired')
            self.assertTrue(all(t < 3600 for t, _ in calls))
            shutil.rmtree(out)
            self.c.m = 0

    def test_waits_are_cut_to_the_time_left(self):
        def script(n, c):
            if n == 1:
                c.m = int(3595 * L.NS)
                raise ConnectionResetError
        _, calls, _, _ = self.dialled(script)
        self.assertEqual(calls[0][1], 8)
        self.assertLess(calls[1][1], 4.1)

    def test_report_catches_a_late_record(self):
        _, _, out, _ = self.go([T.market()], minutes=1)
        lines = (out / 'raw.jsonl').read_text().splitlines()
        stop = json.loads(lines[-1])
        stop['event']['deadline_ns'] = json.loads(lines[-2])['mono_ns']
        (out / 'raw.jsonl').write_text('\n'.join(lines[:-1] + [L.canon(stop)]) + '\n')
        self.assertFalse(L.verify(out)['checks']['Nothing recorded after the time limit'])


class Expiry(T.Base):
    """C2: Codex's HOLD b6b61a15. Six confirmed streams, quotes every 4 s, then silence, with a receive that returns late."""
    def hour(self, last, arrives, answered=True, final=None):
        """Last quotes at `last` s. The receive that reaches the end of the hour returns at `arrives` s, then `final` is raised."""
        case, c = self, T.Clock()
        class Sock(T.Fake):
            pings, closes, u, due = [], [], 0, 2.0
            def ping(self):
                Sock.pings.append(self.c.m / L.NS)
                return T.Pong(answered)
            def close(self): Sock.closes.append(self.c.m / L.NS)
            def recv(self, timeout):
                if self.q:
                    return self.q.pop(0)
                now = self.c.m / L.NS
                if Sock.due <= last and now + timeout >= Sock.due:
                    self.c.m = max(self.c.m, round(Sock.due * L.NS))
                    Sock.due = last if last - 4 < Sock.due < last else Sock.due + 4
                    Sock.u += 1
                    self.q = [T.q(s, 100, 101, Sock.u) for s in ('ETHUSD', 'SOLUSD', 'BTCUSD')]
                    return self.q.pop(0)
                if now + timeout > 3599.9:
                    self.c.m = round(arrives * L.NS)
                    if final:
                        raise final
                else:
                    self.c.sleep(timeout)
                raise TimeoutError
        calls = []
        def dial(timeout):
            calls.append(c.m / L.NS)
            return Sock(c, None)
        out = case.root / f'e{len(list(case.root.iterdir()))}'
        out.mkdir()
        s = L.Session(out, dial, dict(clock_offset_s=0.0), wall=c.wall, mono=c.mono, sleep=c.sleep, echo=lambda x: None)
        why = s.run()
        recs = [json.loads(x) for x in (out / 'raw.jsonl').read_text().splitlines()]
        self.assertTrue(all(r['mono_ns'] < 3600 * L.NS for r in recs[:-1]))
        self.assertEqual((recs[-1]['event']['kind'], calls), ('STOP', [0]))
        self.assertTrue(all(p < 3600 for p in Sock.pings), Sock.pings)
        self.assertEqual(len(Sock.closes), 1)
        d = L.verify(out)
        self.assertEqual((d['problems'], d['checks']['Server confirmed all six streams by name']), ([], True))
        return why, d, Sock.pings, recs

    def test_codex_late_timeout_sends_no_ping(self):
        for arrives in (3600.0, 3600.05):
            why, d, pings, recs = self.hour(3569.95, arrives)
            self.assertEqual((why, pings), ('duration_expired', []))
            quotes = [r['mono_ns'] / L.NS for r in recs if 'BTCUSD' in r.get('body', '')]
            self.assertEqual(quotes[-1], 3569.95)
            # Replay is sound and the hour is complete, but the last 30.05 s were never explained: not a healthy session.
            self.assertEqual(({k for k, v in d['checks'].items() if not v}, d['system_check'], d['stop']),
                             ({'No silence over 30 seconds left unexplained'}, 'FAIL', 'duration_expired'))

    def test_early_timeout_still_probes(self):
        why, d, pings, _ = self.hour(3560, 3600.05)
        self.assertEqual((why, len(pings), d['counts']['quiet_but_alive'], d['system_check']), ('duration_expired', 1, 1, 'PASS'))
        self.assertTrue(3590 < pings[0] < 3590.5)

    def test_probe_unanswered_at_expiry_is_not_healthy(self):
        why, d, pings, _ = self.hour(3565, 3600.05, answered=False)
        self.assertEqual((why, len(pings), d['system_check']), ('duration_expired', 1, 'FAIL'))

    def test_ordinary_end_is_healthy(self):
        why, d, pings, _ = self.hour(3598, 3600.05)
        self.assertEqual((why, pings, d['system_check']), ('duration_expired', [], 'PASS'))

    def test_interruption_either_side_of_the_limit(self):
        for arrives, gaps in ((3599.95, 1), (3600.0, 0), (3600.05, 0)):
            why, d, pings, _ = self.hour(3590, arrives, final=ConnectionResetError())
            self.assertEqual((why, pings, len(d['gaps'])), ('duration_expired', [], gaps))

    def test_the_library_sends_no_background_pings(self):
        with mock.patch('websockets.sync.client.connect') as c:
            L.dial(3)
        k = c.call_args.kwargs
        self.assertEqual((k['ping_interval'], k['close_timeout'], k['open_timeout'], k['legacy']), (None, 2, 3, True))


class Duplicates(T.Figures):
    def test_codex_identical_pair(self):
        st, rows, _ = self.feed(self.ticks(2, [(1.1, T.q('BTCUSD', 100, 101, 10)), (1.2, T.q('BTCUSD', 100, 101, 10))]))
        y = st.syms['BTCUSD']
        self.assertEqual((y.messages, y.quotes, y.updates, y.repeats), (2, 1, 1, 1))
        self.assertEqual([r['flags'] for r in rows], [[], ['DUPLICATE']])

    def test_repeats_change_no_figure(self):
        base = [(i + .1, T.q('BTCUSD', 100 + i % 3, 101 + i % 3, i + 1)) for i in range(59)]
        again = [(t + .3, x) for t, x in base]
        a = self.feed(self.ticks(60, base))
        b = self.feed(self.ticks(60, base + again))
        self.assertEqual(a[2], b[2])
        self.assertEqual((a[0].syms['BTCUSD'].longest_quiet, b[0].syms['BTCUSD'].repeats), (b[0].syms['BTCUSD'].longest_quiet, 59))

    def test_stale_conflicting_invalid_and_advancing_are_distinct(self):
        st, rows, _ = self.feed(self.ticks(3, [(1.1, T.q('BTCUSD', 100, 101, 10)), (1.2, T.q('BTCUSD', 99, 100, 9)), (1.3, T.q('BTCUSD', 100, 101, 11)),
                                               (1.4, T.q('BTCUSD', 100, 102, 11)), (1.5, T.q('BTCUSD', 100, 101, 11)), (1.6, T.q('BTCUSD', '-1', 101, 12)), (1.7, T.q('BTCUSD', 100, 101, 12))]))
        self.assertEqual([r['flags'] for r in rows], [[], ['STALE'], [], ['CONFLICTING'], ['DUPLICATE'], ['INVALID'], []])
        self.assertEqual((st.syms['BTCUSD'].quotes, st.count['stale_quotes'], st.count['duplicate_quotes'], st.count['conflicting_quotes'], st.count['invalid']), (3, 1, 1, 1, 1))

    def test_same_quote_after_a_gap_is_in_force_but_not_new(self):
        x = T.q('BTCUSD', 100, 101, 10)
        st, rows, _ = self.feed(self.ticks(8, [(1.1, x), (2.1, dict(kind='DROP', why='t')), (3.1, dict(kind='CONNECTED')), (4.1, x), (5.1, x)]))
        self.assertEqual([r['flags'] for r in rows], [[], ['DUPLICATE', 'RESTORED'], ['DUPLICATE']])
        self.assertEqual((st.syms['BTCUSD'].quotes, st.syms['BTCUSD'].quote is not None), (1, True))

    def test_a_repeated_crossed_quote_stays_unusable(self):
        x = T.q('BTCUSD', 101, 100, 10)
        st, rows, _ = self.feed(self.ticks(8, [(1.1, x), (2.1, dict(kind='DROP', why='t')), (3.1, dict(kind='CONNECTED')), (4.1, x)]))
        self.assertEqual((rows[-1]['flags'], st.syms['BTCUSD'].quote), (['DUPLICATE'], None))


class Repeats(T.Base):
    def test_raw_repeats_are_kept(self):
        m = T.market()
        _, d, out, _ = self.go([lambda s, c: [y for x in m(s, c) for y in (x, x)]], minutes=1)
        v = d['summary']['ETHUSD']
        self.assertEqual((v['quote_messages'], v['quote_repeats']), (2 * v['quote_updates'], v['quote_updates']))
        self.assertEqual((out / 'raw.jsonl').read_text().count('ethusd@bookTicker\\"'), 2 * v['quote_updates'] + 1)     # +1: the confirmation


class Tty(io.StringIO):
    def isatty(self): return True


class Authority(unittest.TestCase):
    """A real git repository, a stand-in for GitHub, and a stand-in account folder, all temporary."""
    def git(self, *a, cwd=None):
        return subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'core.autocrlf=false', '-c', 'commit.gpgsign=false', *a],
                              cwd=cwd or self.repo, check=True, capture_output=True).stdout.decode().strip()

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(tmp.cleanup)
        self.top = Path(tmp.name).resolve()
        self.repo, self.hub, self.home = self.top / 'repo', self.top / 'hub.git', self.top / 'account'
        self.here = self.repo / 'code'
        self.here.mkdir(parents=True)
        self.git('init', '-q')
        self.git('config', 'core.autocrlf', 'false')
        self.git('init', '-q', '--bare', str(self.hub), cwd=self.top)
        (self.here / 'live.py').write_bytes(b'print()\n')
        (self.here / G.MANIFEST).write_bytes(f'{G.hashlib.sha256(b"print()" + bytes([10])).hexdigest()}  live.py\n'.encode())
        self.git('add', '.')
        self.git('commit', '-qm', 'candidate')
        self.head = self.git('rev-parse', 'HEAD')
        self.manifest = G.hashlib.sha256((self.here / G.MANIFEST).read_bytes()).hexdigest()
        for p in (mock.patch.object(G, 'REMOTE', str(self.hub)), mock.patch.object(G, 'account_folder', lambda: self.home)):
            p.start()
            self.addCleanup(p.stop)

    def approve(self, push=True, change=None, newline='\n', **ch):
        """Codex's side: a commit on top of the candidate that adds the PASS record."""
        d = dict(verdict='PASS', candidate_commit=self.head, manifest_sha256=self.manifest, **L.TERMS)
        d.update(ch)
        work = self.top / 'codex'
        shutil.rmtree(work, ignore_errors=True)
        self.git('worktree', 'prune')
        self.git('worktree', 'add', '-q', '--detach', '-f', str(work), self.head)
        (work / 'code' / G.PASS_FILE).write_bytes(newline.join([G.PASS_HEAD] + [f'{k}: {v}' for k, v in d.items()] + ['']).encode())
        if change:
            (work / 'code' / 'live.py').write_bytes(change)
        self.git('add', '.', cwd=work)
        self.git('commit', '-qm', 'pass', cwd=work)
        c = self.git('rev-parse', 'HEAD', cwd=work)
        if push:
            self.git('push', '-qf', str(self.hub), f'{c}:{G.PASS_REF}', cwd=work)
        return c

    def proof(self, c):
        return G.independent_pass(self.here, c, L.TERMS)

    def refused(self, f, *a, **k):
        with self.assertRaises(G.Refused) as e:
            f(*a, **k)
        return str(e.exception)

    # the PASS
    def test_genuine_pass_is_accepted(self):
        for nl in ('\n', '\r\n'):
            c = self.approve(newline=nl)
            self.assertEqual(self.proof(c), dict(candidate_commit=self.head, manifest_sha256=self.manifest, verification_commit=c))

    def test_codex_fabricated_identity(self):
        self.approve()
        for bad in ('0' * 40, 'a' * 40, HOLD, 'b6b61a15bf6cfd7b1efeff4ce975503ace135c5e', 'f9a6ead86aa6c87e0d85dc3755e4d706f16249e7', HOLD[:12], '', self.head, 'HEAD', G.PASS_REF):
            self.refused(self.proof, bad)

    def test_real_commit_that_was_never_published(self):
        c = self.approve(push=False)
        self.refused(self.proof, c)
        self.approve(verdict='HOLD')                        # the published tip is something else
        self.assertIn('not the current tip', self.refused(self.proof, c))

    def test_hold_and_mismatches(self):
        for ch in (dict(verdict='HOLD'), dict(verdict='pass'), dict(candidate_commit='b' * 40), dict(manifest_sha256='b' * 64), dict(scope='anything'),
                   dict(limits=L.TERMS['limits'].replace('250000000', '1073741824')), dict(note='extra')):
            self.refused(self.proof, self.approve(**ch))

    def test_withdrawn_or_missing_or_unreachable(self):
        c = self.approve()
        self.approve(verdict='HOLD')
        self.refused(self.proof, c)
        self.git('push', '-q', str(self.hub), f':{G.PASS_REF}')
        self.refused(self.proof, c)
        with mock.patch.object(G, 'REMOTE', str(self.top / 'nowhere')):
            self.refused(self.proof, c)

    def test_verification_that_edits_the_code(self):
        self.assertIn('altered', self.refused(self.proof, self.approve(change=b'print(1)\n')))

    def test_local_changes(self):
        c = self.approve()
        (self.here / 'json.py').write_bytes(b'')
        self.refused(self.proof, c)
        (self.here / 'json.py').unlink()
        self.proof(c)
        (self.here / 'live.py').write_bytes(b'print(2)\n')
        self.refused(self.proof, c)

    def test_pass_for_another_candidate(self):
        c = self.approve()
        (self.repo / 'other').write_bytes(b'x')
        self.git('add', '.')
        self.git('commit', '-qm', 'later')
        self.refused(self.proof, c)

    def test_git_environment_cannot_redirect(self):
        c = self.approve()
        with mock.patch.dict(os.environ, GIT_DIR=str(self.hub), GIT_WORK_TREE=str(self.top)):
            self.proof(c)

    # the grant
    def grant(self):
        p = self.proof(self.approve())
        text, gid = G.issue(p, L.TERMS, NOW)
        return p, text.encode(), gid

    def use(self, p, data, now=NOW):
        f = self.top / 'g.txt'
        f.write_bytes(data)
        return G.consume(G.load(f), p, L.TERMS, now)

    def test_codex_newline_replay(self):
        p, lf, gid = self.grant()
        crlf = lf.replace(b'\n', b'\r\n')
        head, *rest = lf.decode().splitlines()
        forms = [crlf, lf, b'\xef\xbb\xbf' + lf, lf + b'\n\n', lf.rstrip(b'\n'), '\n'.join([head] + rest[::-1]).encode()]
        self.assertEqual({G.identity(G.parse(x, G.GRANT_HEAD, G.KEYS, 'g')) for x in forms}, {gid})
        self.assertEqual(self.use(p, crlf), gid)
        for x in forms:
            self.refused(self.use, p, x)

    def test_edited_grant_is_not_new_authority(self):
        p, lf, _ = self.grant()
        for a, b in ((b'15:00:00Z', b'15:00:01Z'), (b'28T', b'29T'), (b'issued_utc: 2026-12-28', b'issued_utc: 2026-12-27'), (b'AUTHORIZE', b'authorize'), (b': one', b':  one'), (b'\n', b'\r\r\n'), (b'3600 ', b'3600  ')):
            self.assertIn(a, lf)
            self.refused(self.use, p, lf.replace(a, b))
        later = lf.replace(b'15:00:00Z', b'15:00:01Z').replace(b'23:00:00Z', b'23:00:01Z')
        self.assertIn('not issued here', self.refused(self.use, p, later, NOW + timedelta(seconds=5)))
        self.use(p, lf)

    def test_time_window(self):
        p, lf, _ = self.grant()
        self.refused(self.use, p, lf, NOW - timedelta(seconds=1))
        self.refused(self.use, p, lf, NOW + timedelta(hours=8))
        self.use(p, lf, NOW + timedelta(hours=7, minutes=59))

    def test_grant_for_another_verification(self):
        p, lf, _ = self.grant()
        self.refused(self.use, dict(p, verification_commit='c' * 40), lf)

    def test_copied_to_another_account_or_registry_lost(self):
        p, lf, _ = self.grant()
        with mock.patch.object(G, 'account_folder', lambda: self.top / 'elsewhere'):
            self.refused(self.use, p, lf)
        self.use(p, lf)
        shutil.rmtree(self.home / 'SentinelLabs' / 'live-grants' / 'consumed')      # deleting the record does not revive the grant
        self.refused(self.use, p, lf)

    def test_restart_and_race(self):
        p, lf, _ = self.grant()
        f = self.top / 'g.txt'
        f.write_bytes(lf)
        code = ('import sys,json;from pathlib import Path;from datetime import datetime,timezone;sys.path.insert(0,sys.argv[1]);import grant as G;'
                'G.account_folder=lambda:Path(sys.argv[2]);p,t=json.loads(sys.argv[4]);G.consume(G.load(sys.argv[3]),p,t,datetime(2026,12,28,15,1,tzinfo=timezone.utc))')
        run = [subprocess.Popen([sys.executable, '-B', '-c', code, str(L.HERE), str(self.home), str(f), json.dumps([p, L.TERMS])], stderr=subprocess.DEVNULL) for _ in range(4)]
        self.assertEqual(sorted(x.wait() for x in run), [0, 1, 1, 1])

    def test_all_contenders_past_every_check_still_give_one_winner(self):
        """C3: the worst interleaving, forced. Eight contenders all see an unused, registered grant before any of them claims it.
        Removing the registration is made to succeed for everyone, so the claim alone must decide."""
        real_unlink = Path.unlink
        for _ in range(20):
            p, lf, gid = self.grant()
            fields, gate, real, won = G.parse(lf, G.GRANT_HEAD, G.KEYS, 'g'), threading.Barrier(8), Path.exists, []
            def exists(path, *a, **k):
                r = real(path, *a, **k)
                if path.parent.name == 'issued':
                    gate.wait(20)
                return r
            def go():
                try:
                    won.append(G.consume(fields, p, L.TERMS, NOW))
                except G.Refused:
                    pass
            with mock.patch.object(Path, 'exists', exists), mock.patch.object(Path, 'unlink', lambda q, *a, **k: real_unlink(q, missing_ok=True)), \
                    mock.patch.object(Path, 'read_bytes', lambda q: G.canon(fields).encode('ascii')):
                ts = [threading.Thread(target=go) for _ in range(8)]
                [x.start() for x in ts]
                [x.join() for x in ts]
            self.assertEqual(won, [gid])
            shutil.rmtree(self.home)

    def test_held_registration(self):
        real, held = Path.unlink, [3]
        def unlink(path, *a, **k):
            if path.parent.name == 'issued' and held[0]:
                held[0] -= 1
                raise PermissionError
            return real(path, *a, **k)
        with mock.patch.object(Path, 'unlink', unlink), mock.patch.object(G.time, 'sleep'):
            p, lf, gid = self.grant()
            self.assertEqual(self.use(p, lf), gid)               # held for a moment
            shutil.rmtree(self.home)
            p, lf, _ = self.grant()
            held[0] = 10 ** 6
            self.refused(self.use, p, lf)                       # held for good: refused, and spent
            held[0] = 0
            self.refused(self.use, p, lf)

    def test_no_rename_in_the_claim(self):
        src = (L.HERE / 'grant.py').read_text('utf-8')
        self.assertNotIn('os.rename(', src)
        self.assertNotIn('os.replace(', src)

    def test_registry_ignores_environment_and_options(self):
        with mock.patch.dict(os.environ):
            a = REAL_FOLDER()
            for k in ('HOME', 'USERPROFILE', 'LOCALAPPDATA', 'APPDATA', 'XDG_DATA_HOME'):
                os.environ[k] = str(self.top)
            self.assertEqual(REAL_FOLDER(), a)
            self.assertTrue(a.is_absolute())

    def test_whole_command_with_two_output_roots(self):
        """main(): authorize, run once, then Codex's changed --root. A stand-in session proves nothing dials twice."""
        c, ran = self.approve(), []
        class Quick:
            def __init__(self, out, dial, meta, key): self.state, self.end, self.out = L.State(), 0, out; ran.append(meta)
            def run(self): return 'founder_quit'
        def verify(out):
            (Path(out) / 'report.md').write_text('r')
            return dict(system_check='FAIL')
        answers = iter([c, 'AUTHORIZE'])
        with mock.patch.object(L, 'HERE', self.here), mock.patch.object(L, 'Session', Quick), mock.patch.object(L, 'verify', verify), mock.patch.object(L, 'preflight', lambda r: (Path(r).mkdir(exist_ok=True), Path(r))[1]), \
                mock.patch.object(sys, 'stdin', Tty()), mock.patch('builtins.input', lambda *_: next(answers)), mock.patch('builtins.print'), mock.patch.object(os, 'startfile', lambda *_: None, create=True):
            one, two = self.top / 'one', self.top / 'two'
            self.assertEqual(L.main(['authorize', '--root', str(one)]), 0)
            f = str(one / f'{G.GRANT_HEAD}.txt')
            self.assertEqual(L.main(['run', '--root', str(one), '--auth', f]), 10)
            for root in (one, two):
                self.refused(L.main, ['run', '--root', str(root), '--auth', f])
        self.assertEqual((len(ran), ran[0]['verification_commit'], list(two.iterdir())), (1, c, []))


REAL_FOLDER = G.account_folder


class Transport(unittest.TestCase):
    def test_exact_pinned_library_only(self):
        import websockets
        self.assertEqual(websockets.__version__, '17.4', 'install exactly websockets==17.4; results with another version do not count')
        with tempfile.TemporaryDirectory() as d:
            for v in ('16.0', '17.5', '17.4.1'):
                with mock.patch.object(websockets, '__version__', v), self.assertRaises(L.Refused):
                    L.preflight(d)


if __name__ == '__main__':
    unittest.main(defaultTest=[x.__name__ for x in (Storage, Duration, Expiry, Duplicates, Repeats, Authority, Transport)])
