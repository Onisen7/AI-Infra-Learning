import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))

from matrix_model import add_into, launch_shape


class LessonTests(unittest.TestCase):
    def test_rectangular_grid_orientation(self):
        self.assertEqual(launch_shape(73, 130), (9, 10))
        self.assertEqual(launch_shape(130, 73), (5, 17))

    def test_output_padding_and_tail(self):
        for rows, cols in ((1, 1), (2, 17), (9, 7), (8, 16), (9, 17), (73, 130)):
            with self.subTest(rows=rows, cols=cols):
                lda, ldb, ldc = cols + 3, cols + 5, cols + 7
                a = [99] * (rows * lda)
                b = [99] * (rows * ldb)
                c = [None] * (rows * ldc + 1)
                for r in range(rows):
                    for col in range(cols):
                        a[r * lda + col] = r * 10 + col
                        b[r * ldb + col] = r - col
                add_into(a, b, c, rows, cols, lda, ldb, ldc)
                self.assertEqual(c, [value for row in range(rows)
                                    for value in [11 * row] * cols + [None] * 7] + [None])

    def test_empty_grid(self):
        self.assertEqual(launch_shape(0, 3), (1, 0))
        output = [None]
        add_into([], [], output, 0, 3, 3, 3, 3)
        self.assertEqual(output, [None])

    def test_requires_valid_leading_dimensions(self):
        with self.assertRaises(ValueError):
            add_into([1], [2], [None], 1, 2, 1, 1, 1)
