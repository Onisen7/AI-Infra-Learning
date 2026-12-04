import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from two_stage_model import assigned_sums, finish_shared, finish_shuffle, stage_one


class ReductionTests(unittest.TestCase):
    def test_both_finish_paths_match_reference(self):
        for n in (0, 1, 127, 128, 129, 1003, 16384, 16385, 32771):
            with self.subTest(n=n):
                values = [i % 17 - 8 for i in range(n)]
                partials = stage_one(values)
                self.assertEqual(finish_shared(partials), sum(values))
                self.assertEqual(finish_shuffle(partials), sum(values))

    def test_tail_partial(self):
        self.assertEqual(stage_one([1] * 128 + [-4]), [128, -4])

    def test_strided_assignment_visits_partial_128(self):
        buffer = [0] * 128 + [9, -4]
        self.assertEqual(assigned_sums(buffer)[:3], [9, -4, 0])
        self.assertEqual(finish_shared(buffer), 5)

    def test_warp_boundaries(self):
        buffer = [0] * 64
        for key, value in ((0, 8), (31, -1), (32, 7), (63, 5)):
            buffer[key] = value
        self.assertEqual(finish_shuffle(buffer), 19)
