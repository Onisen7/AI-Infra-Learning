import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))

from reduction_model import block_partials, sequential_sum


class LessonTests(unittest.TestCase):
    def test_block_boundaries_and_odd_lengths(self):
        for size in (0, 1, 3, 127, 128, 129, 1003):
            with self.subTest(size=size):
                data = [index % 17 - 8 for index in range(size)]
                self.assertEqual(block_partials(data), [sum(data[i:i + 128]) for i in range(0, size, 128)])

    def test_non_associative_example(self):
        data = [100_000_000.0, 1.0, -100_000_000.0]
        self.assertEqual(sequential_sum(data), 0.0)
        self.assertEqual(block_partials(data, 4), [1.0])

    def test_rejects_non_power_of_two(self):
        with self.assertRaises(ValueError):
            block_partials([1, 2, 3], 3)

    def test_all_negative(self):
        self.assertEqual(block_partials([-3, -4, -1], 2), [-7.0, -1.0])
