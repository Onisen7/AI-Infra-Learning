import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))

from vector_add_model import execute_into, launch_grid, reference


class LessonTests(unittest.TestCase):
    def test_ceiling_division(self):
        self.assertEqual([launch_grid(n) for n in (0, 1, 127, 128, 129)], [0, 1, 1, 1, 2])

    def test_output_and_guard(self):
        for size in (0, 1, 127, 128, 129, 1003):
            a = [(i % 31 - 14) / 4 for i in range(size)]
            b = [(i % 17 - 8) / 8 for i in range(size)]
            output = [None] * (size + 1)
            execute_into(a, b, output)
            self.assertEqual(output, reference(a, b) + [None])

    def test_signed_fraction(self):
        self.assertEqual(reference([0.5, -2, 5], [0.25, 3, -1]), [0.75, 1, 4])

    def test_invalid_lengths_or_block(self):
        with self.assertRaises(ValueError):
            execute_into([1], [], [None])
        with self.assertRaises(ValueError):
            launch_grid(1, 0)
