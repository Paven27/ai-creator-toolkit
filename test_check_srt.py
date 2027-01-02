import unittest
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from check_srt import validate

class SubtitleTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(validate('1\n00:00:00,000 --> 00:00:01,000\nHello'), [])
    def test_empty(self):
        self.assertTrue(validate(''))
    def test_bad_index(self):
        self.assertIn('Cue 1: unexpected index', validate('2\n00:00:00,000 --> 00:00:01,000\nHello'))
    def test_bad_time(self):
        self.assertTrue(validate('1\n00:00:60,000 --> 00:00:01,000\nHello'))
    def test_reverse(self):
        self.assertTrue(validate('1\n00:00:02,000 --> 00:00:01,000\nHello'))
    def test_overlap(self):
        self.assertTrue(validate('1\n00:00:00,000 --> 00:00:02,000\nHello\n\n2\n00:00:01,000 --> 00:00:03,000\nWorld'))
    def test_intentional_overlap_allowed(self):
        text = '1\n00:00:00,000 --> 00:00:03,000\nHello\n\n2\n00:00:02,000 --> 00:00:04,000\nWorld'
        self.assertTrue(validate(text))
        self.assertEqual(validate(text, allow_overlaps=True), [])

    def test_allow_overlaps_still_checks_order(self):
        text = '1\n00:00:02,000 --> 00:00:03,000\nHello\n\n2\n00:00:01,000 --> 00:00:04,000\nWorld'
        self.assertIn('Cue 2: starts before the preceding cue',
                      validate(text, allow_overlaps=True))

    def test_allow_overlaps_still_checks_reversed_times(self):
        self.assertTrue(validate('1\n00:00:02,000 --> 00:00:01,000\nHello',
                                 allow_overlaps=True))

    def test_cli_allow_overlaps(self):
        script = Path(__file__).with_name('check_srt.py')
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / 'overlap.srt'
            file.write_text('1\n00:00:00,000 --> 00:00:03,000\nHello\n\n2\n00:00:02,000 --> 00:00:04,000\nWorld', encoding='utf-8')
            self.assertEqual(subprocess.run([sys.executable, str(script), str(file)], capture_output=True).returncode, 1)
            self.assertEqual(subprocess.run([sys.executable, str(script), '--allow-overlaps', str(file)], capture_output=True).returncode, 0)

    def test_missing_text(self):
        self.assertTrue(validate('1\n00:00:00,000 --> 00:00:01,000'))
    def test_crlf(self):
        self.assertEqual(validate('1\r\n00:00:00,000 --> 00:00:01,000\r\nHello'), [])

    def test_multiple_blank_lines(self):
        self.assertEqual(validate('1\n00:00:00,000 --> 00:00:01,000\nHello\n\n\n  \n2\n00:00:01,000 --> 00:00:02,000\nWorld'), [])
    def test_cr_only(self):
        self.assertEqual(validate('1\r00:00:00,000 --> 00:00:01,000\rHello'), [])
    def test_bom_and_multilingual_text(self):
        self.assertEqual(validate('\ufeff1\n00:00:00,000 --> 00:00:01,000\nSelamat datang! வணக்கம்'), [])
    def test_non_ascii_timestamp(self):
        self.assertTrue(validate('1\n00:00:00,٠٠٠ --> 00:00:01,000\nHello'))
    def test_invalid_cue_does_not_cascade(self):
        self.assertEqual(validate('1\n00:00:09,000 --> 00:00:08,000\nBad\n\n2\n00:00:01,000 --> 00:00:02,000\nGood'), ['Cue 1: end must follow start'])
    def test_batch_json_mixed_results(self):
        script = Path(__file__).with_name('check_srt.py')
        with tempfile.TemporaryDirectory() as tmp:
            good = Path(tmp) / 'valid Tamil வணக்கம்.srt'
            bad = Path(tmp) / 'invalid.srt'
            good.write_text('1\n00:00:00,000 --> 00:00:01,000\nHello', encoding='utf-8')
            bad.write_text('invalid', encoding='utf-8')
            result = subprocess.run([sys.executable, str(script), '--json', str(good), str(bad)], capture_output=True)
            self.assertEqual(result.returncode, 1)
            report = json.loads(result.stdout)
            self.assertEqual(report['exit_code'], 1)
            self.assertEqual([x['status'] for x in report['files']], ['valid', 'invalid'])
            self.assertEqual(report['files'][0]['file'], str(good))
            self.assertEqual(report['files'][0]['errors'], [])
            self.assertTrue(report['files'][1]['errors'])

    def test_batch_continues_after_unreadable_file(self):
        script = Path(__file__).with_name('check_srt.py')
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / 'missing.srt'
            good = Path(tmp) / 'valid.srt'
            good.write_text('1\n00:00:00,000 --> 00:00:01,000\nHello', encoding='utf-8')
            result = subprocess.run([sys.executable, str(script), '--json', str(missing), str(good)], capture_output=True)
            self.assertEqual(result.returncode, 2)
            report = json.loads(result.stdout)
            self.assertEqual([x['status'] for x in report['files']], ['unreadable', 'valid'])

    def test_batch_text_identifies_files(self):
        script = Path(__file__).with_name('check_srt.py')
        with tempfile.TemporaryDirectory() as tmp:
            a = Path(tmp) / 'a.srt'
            b = Path(tmp) / 'b.srt'
            a.write_text('1\n00:00:00,000 --> 00:00:01,000\nHello', encoding='utf-8')
            b.write_text('invalid', encoding='utf-8')
            result = subprocess.run([sys.executable, str(script), str(a), str(b)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn('a.srt', result.stdout)
            self.assertIn('b.srt', result.stdout)

    def test_batch_all_valid(self):
        script = Path(__file__).with_name('check_srt.py')
        with tempfile.TemporaryDirectory() as tmp:
            a = Path(tmp) / 'a.srt'
            b = Path(tmp) / 'b.srt'
            for file in (a, b):
                file.write_text('1\n00:00:00,000 --> 00:00:01,000\nHello', encoding='utf-8')
            result = subprocess.run([sys.executable, str(script), '--json', str(a), str(b)], capture_output=True)
            self.assertEqual(result.returncode, 0)
            self.assertEqual(json.loads(result.stdout)['exit_code'], 0)

    def test_cli_exit_codes(self):
        script = Path(__file__).with_name('check_srt.py')
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / 'sample.srt'
            for text, expected in [('1\n00:00:00,000 --> 00:00:01,000\nHello', 0), ('invalid', 1)]:
                file.write_text(text, encoding='utf-8')
                result = subprocess.run([sys.executable, str(script), str(file)], capture_output=True)
                self.assertEqual(result.returncode, expected)
            file.unlink()
            result = subprocess.run([sys.executable, str(script), str(file)], capture_output=True)
            self.assertEqual(result.returncode, 2)

if __name__ == '__main__':
    unittest.main()
