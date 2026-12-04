import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from transpose_model import transpose_into


class TransposeTests(unittest.TestCase):
    def test_rectangular_layouts_and_guards(self):
        for rows, cols in ((1, 1), (1, 17), (19, 1), (8, 16), (9, 17), (73, 130)):
            lda, ldt = cols + 3, rows + 7
            matrix = [[row * 101 + col for col in range(cols)] for row in range(rows)]
            source = [x for row in matrix for x in row + [None] * 3]
            oracle = [x for row in zip(*matrix) for x in [*row, *([None] * 7)]] + [None]
            for bx, by in ((16, 8), (32, 8)):
                for read_major in (True, False):
                    with self.subTest(rows=rows, cols=cols, bx=bx, read_major=read_major):
                        output = [None] * (cols * ldt + 1)
                        transpose_into(source, output, rows, cols, lda, ldt, bx, by, read_major)
                        self.assertEqual(output, oracle)

    def test_double_transpose(self):
        source = list(range(15))
        first, second = [None] * 15, [None] * 15
        transpose_into(source, first, 3, 5, 5, 3, 4, 2, True)
        transpose_into(first, second, 5, 3, 3, 5, 4, 2, False)
        self.assertEqual(second, source)

    def test_invalid_stride(self):
        with self.assertRaises(ValueError):
            transpose_into([1, 2], [None, None], 1, 2, 1, 1, 16, 8, True)

    def test_invalid_output_size(self):
        with self.assertRaises(ValueError):
            transpose_into([1, 2], [None], 1, 2, 2, 1, 16, 8, False)
