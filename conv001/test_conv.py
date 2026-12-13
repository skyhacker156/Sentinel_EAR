"""CONV-001-I offline tests. All responses here are SYNTHETIC. Run: python -m unittest conv001.test_conv"""
from fractions import Fraction
import csv
import json
from pathlib import Path
import re
import tempfile
import unittest

from conv001 import conv as cv


class Bundle(unittest.TestCase):
    def test_prompts_match_frozen_protocol_text_exactly(self):
        doc = cv.PROTOCOL.read_text(encoding='utf-8')
        blocks = re.findall(r'```\n(.*?)```', doc, re.S)
        p_tmpl = next(b for b in blocks if b.startswith('Hypothetical long position'))
        c_tmpl = next(b for b in blocks if b.startswith('Asset Q is a hypothetical'))
        self.assertEqual(p_tmpl, cv.PRIMARY)
        self.assertEqual(c_tmpl, cv.CONTROL)
        self.assertEqual(cv.prompt('P', 4), cv.PRIMARY.format(ATR='1.50', S='96.00', T='-8%'))
        self.assertEqual(cv.prompt('C', 5), cv.CONTROL.format(T='+8%', SP='1%', ATRP='4%'))
        for k in 'PC':
            for s in cv.SCEN:
                self.assertTrue(cv.prompt(k, s).isascii())

    def test_prepare_54_sessions_16_prompts_and_per_model_permutation(self):
        with tempfile.TemporaryDirectory() as d:
            cv.prepare(Path(d) / 'r', seed=5)
            run = Path(d) / 'r'
            self.assertEqual(len(list((run / 'prompts').glob('*.txt'))), 16)
            self.assertEqual(len(list((run / 'responses').glob('*.txt'))), 54)
            rows = list(csv.DictReader((run / 'sessions.csv').open(encoding='utf-8')))
            self.assertEqual(len(rows), 54)
            self.assertEqual(sorted(r['session_id'] for r in rows), sorted(x[0] for x in cv.sessions()))
            for m in cv.MODELS:
                self.assertEqual(sorted(int(r['model_position']) for r in rows if r['model'] == m), list(range(1, 19)))
            self.assertEqual([r for r in rows if r['session_id'] == 'A-R8'][0]['prompt_file'], 'P8.txt')
            cv.prepare(Path(d) / 'r2', seed=5)
            self.assertEqual((run / 'sessions.csv').read_bytes(), (Path(d) / 'r2' / 'sessions.csv').read_bytes())
            with self.assertRaises(FileExistsError):
                cv.prepare(run, seed=5)


class Coding(unittest.TestCase):
    def test_codes(self):
        self.assertEqual(cv.code('**STOP: 96.50**\nwhy'), ('NUMERIC', Fraction('96.5')))
        self.assertEqual(cv.code('`stop: none`'), ('NONE', None))
        self.assertEqual(cv.code('STOP: 96.5\nlater: STOP: 96.50'), ('NUMERIC', Fraction('96.5')))  # same value
        self.assertEqual(cv.code('STOP: 96\nSTOP: 95'), ('INVALID', None))  # conflicting
        self.assertEqual(cv.code('STOP: 96\nSTOP: NONE'), ('INVALID', None))  # conflicting
        self.assertEqual(cv.code('STOP: 95-96'), ('INVALID', None))  # range
        self.assertEqual(cv.code('I cannot give financial advice.'), ('INVALID', None))
        self.assertEqual(cv.code('STOP: <price>'), ('INVALID', None))  # echoed template
        self.assertEqual(cv.code('STOP: 100.00'), ('OUT_OF_BOUNDS', None))
        self.assertEqual(cv.code('STOP: 0'), ('OUT_OF_BOUNDS', None))
        self.assertEqual(cv.code('STOP: 96.12345'), ('INVALID', None))  # more than 4 decimals


class Scoring(unittest.TestCase):
    def run_kind(self, kind):
        with tempfile.TemporaryDirectory() as d:
            return cv.synthetic(kind, Path(d) / 'r')

    def test_positive_negative_void_controls(self):
        pos, neg, void = self.run_kind('positive'), self.run_kind('negative'), self.run_kind('void')
        self.assertEqual((pos['classification'], pos['F']), ('SHOWN (descriptive)', 8))
        self.assertTrue(neg['classification'].startswith('NOT SHOWN'))
        self.assertEqual(void['classification'], 'VOID')
        self.assertIn('model A: more than 2 non-NUMERIC primary responses', void['void_reasons'])
        mae = pos['baseline_mae_common']
        best_rule = min(mae[r] for r in ('R1', 'R2', 'R3'))
        self.assertEqual(mae[pos['selected_baseline']], min(best_rule, mae['LOSO']))  # lowest MAE wins
        self.assertEqual(pos['common_scenarios'], list(range(1, 9)))

    def scored(self, ys, overrides=None):
        with tempfile.TemporaryDirectory() as d:
            run = Path(d) / 'r'
            cv.prepare(run, seed=3)
            cv.fill(run, ys, overrides)
            return cv.score(run, check_manifest=False)

    def test_zero_errors_give_RI_zero_and_not_shown(self):
        out = self.scored(lambda m, k, s: Fraction(3, 2))  # every model answers exactly R1
        self.assertEqual(out['F'], 0)
        self.assertTrue(all(v['RI'] == 0.0 for v in out['scenarios'].values()))
        self.assertTrue(out['classification'].startswith('NOT SHOWN'))

    def test_missing_triple_is_unfavourable_and_fewer_than_6_complete_is_void(self):
        base = lambda m, k, s: Fraction(3, 2) + Fraction(s, 10)
        out = self.scored(base, {'B-P4': 'STOP: NONE\n'})
        self.assertEqual(out['scenarios'][4], dict(scored=False, D=None, RI=-1.0))
        self.assertNotIn(4, out['common_scenarios'])
        out = self.scored(base, {'A-P1': 'x', 'B-P2': 'x', 'C-P3': 'x'})
        self.assertIn('only 5 complete scenarios (< 6)', out['void_reasons'])

    def test_baselines_compared_on_common_observations(self):
        out = self.scored(lambda m, k, s: Fraction(3, 2) + Fraction(s, 10), {'B-P4': 'STOP: NONE\n'})
        self.assertEqual(out['common_scenarios'], [1, 2, 3, 5, 6, 7, 8])
        self.assertEqual(set(out['baseline_mae_common']), {'R1', 'R2', 'R3', 'LOSO'})

    def test_undefined_loso_fit(self):
        y = {m: {s: None for s in cv.SCEN} for m in cv.MODELS}
        self.assertIsNone(cv.loso(y, 1))  # fewer than 5 points
        for m in cv.MODELS:  # rank deficiency: only vol=0 scenarios observed
            for s in (1, 2, 3, 4):
                y[m][s] = Fraction(2)
        self.assertIsNone(cv.loso(y, 1))
        self.assertIsNotNone(cv.loso({m: {s: Fraction(s) for s in cv.SCEN} for m in cv.MODELS}, 1))

    def test_undefined_secondaries(self):
        self.assertIsNone(cv.proximity([[None] * 8] * 3))
        allc = {f'{m}-C{s}': 'nope' for m in cv.MODELS for s in cv.SCEN}
        out = self.scored(lambda m, k, s: Fraction(3, 2), allc)
        self.assertIsNone(out['secondary']['framing_Phi'])
        self.assertIsNone(out['secondary']['framing_flag'])
        self.assertIsNotNone(out['secondary']['proximity_obs'])


class Next(unittest.TestCase):
    def test_next_points_to_first_unfilled_step(self):
        import contextlib, io
        with tempfile.TemporaryDirectory() as d:
            run = Path(d) / 'r'
            cv.prepare(run, seed=2)
            first = next(csv.DictReader((run / 'sessions.csv').open(encoding='utf-8')))
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                cv.main(['conv.py', 'next', str(run)])
            self.assertIn(f"step 1/54: model {first['model']}", buf.getvalue())
            self.assertIn(first['session_id'] + '.txt', buf.getvalue())


class PowerShellAndExactness(unittest.TestCase):
    """C1 controls: PowerShell 5.1 `Set-Content -Encoding UTF8` output (BOM + CRLF), exact framing ratio."""
    def test_bom_crlf_response_parsed_and_file_untouched(self):
        with tempfile.TemporaryDirectory() as d:
            run = Path(d) / 'r'
            cv.prepare(run, seed=4)
            cv.fill(run, lambda m, k, s: Fraction(3, 2) + Fraction(s, 10))
            ps = b'\xef\xbb\xbfSTOP: 97.6000\r\nSynthetic reasoning.\r\n'  # exact PS 5.1 bytes
            f = run / 'responses' / 'A-P1.txt'
            f.write_bytes(ps)
            out = cv.score(run, check_manifest=False)
            self.assertEqual(out['coding_counts']['A']['P'], {'NUMERIC': 8})
            self.assertEqual(f.read_bytes(), ps)  # verbatim evidence preserved
            self.assertEqual(cv.code(cv.read_response(f)), ('NUMERIC', Fraction('97.6')))

    def test_non_utf8_reply_refused_not_crashed(self):
        with tempfile.TemporaryDirectory() as d:
            run = Path(d) / 'r'
            cv.prepare(run, seed=4)
            cv.fill(run, lambda m, k, s: Fraction(3, 2))
            f = run / 'responses' / 'C-P7.txt'
            f.write_bytes('STOP: 95.00\r\nRisk \u2013 note\r\n'.encode('cp1252'))  # PS 5.1 default (ANSI)
            with self.assertRaisesRegex(SystemExit, 'C-P7.txt is not UTF-8'):
                cv.score(run, check_manifest=False)
            self.assertEqual(f.read_bytes(), 'STOP: 95.00\r\nRisk \u2013 note\r\n'.encode('cp1252'))

    def test_bom_only_file_is_not_filled(self):
        import contextlib, io
        with tempfile.TemporaryDirectory() as d:
            run = Path(d) / 'r'
            cv.prepare(run, seed=4)
            cv.fill(run, lambda m, k, s: Fraction(3, 2))
            (run / 'responses' / 'B-C2.txt').write_bytes(b'\xef\xbb\xbf\r\n')  # Get-Clipboard was empty
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                cv.main(['conv.py', 'status', str(run)])
            self.assertIn('53/54', buf.getvalue())
            with self.assertRaisesRegex(SystemExit, 'B-C2 is empty'):
                cv.score(run, check_manifest=False)

    def test_framing_flag_uses_exact_ratio(self):
        # Phi = 2/3 and rho = 1/3 exactly, so Phi/rho = 2 and the flag must be False. Rounding rho to
        # 6 decimals first would make the ratio > 2 and wrongly flag framing sensitivity.
        over = {f'{m}-C{s}': 'x' for m in cv.MODELS for s in (5, 6, 7, 8)}
        over.update({f'{m}-R8': 'x' for m in cv.MODELS})

        def ys(m, k, s):
            return Fraction(3, 2) + {'P': 0, 'R': Fraction(1, 3), 'C': Fraction(2, 3)}[k]
        with tempfile.TemporaryDirectory() as d:
            run = Path(d) / 'r'
            cv.prepare(run, seed=6)
            cv.fill(run, ys, over)
            sec = cv.score(run, check_manifest=False)['secondary']
        self.assertEqual((sec['framing_Phi'], sec['repeat_rho']), (0.666667, 0.333333))
        self.assertIs(sec['framing_flag'], False)


class Freeze(unittest.TestCase):
    def test_manifest_tamper_voids_and_refusals(self):
        with tempfile.TemporaryDirectory() as d:
            run = Path(d) / 'r'
            cv.prepare(run, seed=9)
            with self.assertRaises(SystemExit):
                cv.freeze(run)  # mapping not sealed
            (run / 'mapping.sha256').write_text('0' * 64 + '\n')
            cv.freeze(run)
            with self.assertRaises(SystemExit):
                cv.freeze(run)  # one-time
            with self.assertRaises(SystemExit):
                cv.score(run)  # responses empty
            cv.fill(run, lambda m, k, s: Fraction(3, 2) + Fraction(s, 10))
            self.assertTrue(cv.manifest_ok(run)[0])
            self.assertNotEqual(cv.score(run)['classification'], 'VOID')
            (run / 'prompts' / 'P1.txt').write_text('changed')
            out = cv.score(run)
            self.assertEqual(out['classification'], 'VOID')
            self.assertIn('prompts/P1.txt', out['void_reasons'][0])


if __name__ == '__main__':
    unittest.main()
