import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))

from puzzle_model import block_totals, fused, separate


class LessonTests(unittest.TestCase):
    def test_activation_and_puzzles_order(self):
        a, b = [-15, -13, 1, 4, -22], [2, 3, -4, 0, 20]
        self.assertEqual(fused(a, b), [0, 0, 7, 14, 8])
        self.assertEqual(fused(a, b), separate(a, b))

    def test_boundary_block_totals(self):
        for size in (0, 1, 127, 128, 129, 1003):
            a = [i % 23 - 15 for i in range(size)]
            b = [(3 * i) % 19 - 12 for i in range(size)]
            expected = [max(left + 10 + right, 0) for left, right in zip(a, b)]
            with self.subTest(size=size):
                self.assertEqual(fused(a, b), expected)
                self.assertEqual(block_totals(separate(a, b), 128), block_totals(expected, 128))

    def test_invalid_inputs(self):
        for method in (separate, fused):
            with self.assertRaises(ValueError):
                method([1], [])
        with self.assertRaises(ValueError):
            block_totals([1], 0)

    def test_block_output_position(self):
        values = [0] * 127 + [3, 5, 0]
        self.assertEqual(block_totals(values, 128), [3, 5])
