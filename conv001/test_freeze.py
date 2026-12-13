"""CONV-001-FREEZE offline tests with a temporary git repository and bare remote. SYNTHETIC data only.
Run: python -m unittest conv001.test_freeze"""
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from conv001 import conv as cv
from conv001 import freeze as fz


def git(cwd, *args):
    return subprocess.run(['git', '-C', str(cwd), *args], check=True, capture_output=True, text=True).stdout.strip()


class Anchoring(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        subprocess.run(['git', 'init', '-q', '--bare', str(t / 'remote.git')], check=True)
        subprocess.run(['git', 'clone', '-q', str(t / 'remote.git'), str(t / 'repo')], check=True, capture_output=True)
        self.repo = t / 'repo'
        for k, v in (('user.email', 't@t'), ('user.name', 't')):
            git(self.repo, 'config', k, v)
        self.old_repo, fz.REPO = fz.REPO, self.repo
        self.run_dir = t / 'run'
        self.mapping = t / 'private' / 'mapping.json'
        self.mapping.parent.mkdir()
        self.mapping.write_text(json.dumps(dict(A='prod-1 v1', B='prod-2 v2', C='prod-3 v3', salt='ab' * 16)))
        cv.prepare(self.run_dir, seed=8)
        (self.run_dir / 'mapping.sha256').write_text(fz.sha(self.mapping) + '\n')
        cv.freeze(self.run_dir)

    def tearDown(self):
        fz.REPO = self.old_repo
        self.tmp.cleanup()

    def publish(self, push=True):
        fz.anchor(self.run_dir, self.mapping)
        git(self.repo, 'add', fz.ANCHOR_PATH)
        git(self.repo, 'commit', '-q', '-m', 'anchor')
        if push:
            git(self.repo, 'push', '-q', 'origin', 'HEAD:founder/conv-001-anchor')
            git(self.repo, 'fetch', '-q', 'origin')
        return git(self.repo, 'rev-parse', 'HEAD')

    def complete(self, commit):
        cv.fill(self.run_dir, lambda m, k, s: Fraction(3, 2) + Fraction(s, 10))
        fz.ledger(self.run_dir)
        return fz.check_mapping(self.run_dir, self.mapping, commit)

    def test_happy_path_match_and_paired_repeat_codes(self):
        c = self.publish()
        self.assertEqual(fz.verify(self.run_dir, c), [])
        self.assertEqual(self.complete(c), 'MATCH')
        out = fz.score(self.run_dir, c)
        self.assertNotEqual(out['classification'], 'VOID')
        self.assertEqual(out['repeat_pairs']['A-R1'], dict(primary_code='NUMERIC', repeat_code='NUMERIC', diff=0.0))
        self.assertEqual(len(out['repeat_pairs']), 6)
        anchored = json.loads(git(self.repo, 'show', f'{c}:{fz.ANCHOR_PATH}'))
        self.assertNotIn('prod-1', json.dumps(anchored))  # mapping content never published

    def test_codex_counterexample_mapping_swap_forces_void(self):
        c = self.publish()
        m = json.loads(self.mapping.read_text())
        m['A'], m['B'] = m['B'], m['A']
        self.mapping.write_text(json.dumps(m))
        self.assertEqual(self.complete(c), 'MISMATCH')
        out = fz.score(self.run_dir, c)
        self.assertEqual(out['classification'], 'VOID')
        self.assertIn('binding: private mapping check is not MATCH against this anchor', out['void_reasons'])

    def test_codex_counterexample_prompt_and_local_manifest_edit_forces_void(self):
        c = self.publish()
        (self.run_dir / 'prompts' / 'P1.txt').write_text('changed')
        man = self.run_dir / 'MANIFEST.sha256'
        lines = [(f"{fz.sha(self.run_dir / 'prompts' / 'P1.txt')}  prompts/P1.txt" if l.endswith('prompts/P1.txt') else l)
                 for l in man.read_text().splitlines()]
        man.write_text('\n'.join(lines) + '\n')
        self.assertTrue(cv.manifest_ok(self.run_dir)[0])  # local check alone would pass
        self.assertIn('manifest_sha256 differs from published anchor', fz.verify(self.run_dir, c))
        self.complete(c)
        self.assertEqual(fz.score(self.run_dir, c)['classification'], 'VOID')

    def test_session_order_response_change_and_missing_mapping_check(self):
        c = self.publish()
        self.complete(c)
        (self.run_dir / 'responses' / 'B-C3.txt').write_text('STOP: 90.00\n')
        out = fz.score(self.run_dir, c)
        self.assertEqual(out['classification'], 'VOID')
        self.assertIn('binding: responses/B-C3.txt changed after ledger', out['void_reasons'])
        (self.run_dir / 'mapping_check.json').unlink()
        self.assertIn('binding: mapping_check.json missing (run check-mapping first)', fz.score(self.run_dir, c)['void_reasons'])
        s = self.run_dir / 'sessions.csv'
        s.write_text(s.read_text().replace('\n', '\r\n'))
        self.assertTrue(any('sessions_csv_sha256' in r or 'manifest' in r for r in fz.verify(self.run_dir, c)))

    def test_unpublished_or_short_commit_refused(self):
        c = self.publish(push=False)
        self.assertEqual(fz.verify(self.run_dir, c), ['anchor commit is not on any fetched remote branch (unpublished)'])
        self.assertEqual(fz.verify(self.run_dir, c[:12]), ['anchor commit must be a full 40-hex SHA'])

    def test_anchor_refusals(self):
        good = self.mapping.read_bytes()
        self.mapping.write_text(json.dumps(dict(A='x', B='y', C='z')))
        with self.assertRaisesRegex(SystemExit, 'salt'):
            fz.anchor(self.run_dir, self.mapping)
        self.mapping.write_text(json.dumps(dict(A='x', B='y', C='z', salt='cd' * 16)))
        with self.assertRaisesRegex(SystemExit, 'differs from the sealed'):
            fz.anchor(self.run_dir, self.mapping)
        self.mapping.write_bytes(good)
        fz.anchor(self.run_dir, self.mapping)
        with self.assertRaisesRegex(SystemExit, 'never replaced'):
            fz.anchor(self.run_dir, self.mapping)
        (self.repo / fz.ANCHOR_PATH).unlink()
        (self.run_dir / 'prompts' / 'C2.txt').write_text('edited')
        with self.assertRaisesRegex(SystemExit, 'local manifest does not verify'):
            fz.anchor(self.run_dir, self.mapping)

if __name__ == '__main__':
    unittest.main()
