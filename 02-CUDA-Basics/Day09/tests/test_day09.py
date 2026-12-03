import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))

from error_model import trace_pipeline


class LessonTests(unittest.TestCase):
    def test_successful_handoff(self):
        stages, data = trace_pipeline([2, -3, 5, 0, -7])
        self.assertEqual(stages, ["h2d", "launch-check", "synchronize", "d2h-and-verify"])
        self.assertEqual(data, [5, 0, 8, 3, -4])

    def test_launch_rejection_never_reaches_sync(self):
        self.assertEqual(trace_pipeline([10], launch_ok=False), (["h2d", "launch-check"], None))

    def test_late_failure_never_reaches_d2h(self):
        self.assertEqual(trace_pipeline([10], execution_ok=False), (["h2d", "launch-check", "synchronize"], None))

    def test_input_ownership(self):
        x = [3, -1]
        trace_pipeline(x)
        self.assertEqual(x, [3, -1])
