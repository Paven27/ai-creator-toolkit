import unittest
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
    def test_missing_text(self):
        self.assertTrue(validate('1\n00:00:00,000 --> 00:00:01,000'))
    def test_crlf(self):
        self.assertEqual(validate('1\r\n00:00:00,000 --> 00:00:01,000\r\nHello'), [])

if __name__ == '__main__':
    unittest.main()
