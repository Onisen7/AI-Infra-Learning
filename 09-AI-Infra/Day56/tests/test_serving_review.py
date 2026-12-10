from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from serving_review import review


class ReviewTests(unittest.TestCase):
    def test_simulation_and_protocol_are_both_reproducible(self):
        result = review()
        self.assertEqual(result["cpu_simulation"], {
            "A_position_4": (3,0),
            "unused_slots": 6,
            "C_starts_whole_batch": 4,
            "C_starts_continuous": 1,
            "reused_prefix_tokens": 2,
        })
        self.assertEqual(result["synthetic_loopback"], {
            "successful_requests": 4,
            "synthetic_output_tokens": 8,
            "first_before_completion": True,
        })
        self.assertEqual(result["real_engine_validation"], "Pending")


if __name__ == "__main__":
    unittest.main()
