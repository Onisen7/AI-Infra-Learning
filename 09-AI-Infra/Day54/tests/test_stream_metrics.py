from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from fixed_stream import fixture
from stream_metrics import event_data, read_stream


class StreamTests(unittest.TestCase):
    def test_metadata_does_not_count_as_first_text(self):
        clock = iter([0.2, 0.5])
        result = read_stream(fixture(), 0.0, clock=lambda: next(clock))
        self.assertEqual((result.first_ms, result.total_ms), (200.0, 500.0))
        self.assertEqual((result.prompt_tokens, result.output_tokens, result.text), (5,2,"Hello world"))

    def test_rejects_truncated_stream_without_done(self):
        with self.assertRaisesRegex(ValueError, "before"):
            read_stream(fixture()[:-2], 0.0, clock=lambda: 0.2)

    def test_sse_groups_continuation_lines(self):
        lines = [b': keepalive\r\n', b'data: one\r\n', b'data: two\r\n', b'\r\n']
        self.assertEqual(list(event_data(lines)), ["one\ntwo"])


if __name__ == "__main__":
    unittest.main()
