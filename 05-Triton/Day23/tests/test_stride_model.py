import importlib.util
from pathlib import Path
import unittest

PATH = Path(__file__).resolve().parents[1] / "examples" / "stride_model.py"
SPEC = importlib.util.spec_from_file_location("day23_stride_model", PATH)
MODEL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODEL)


class StrideTests(unittest.TestCase):
    def test_transpose_view_plus_contiguous(self):
        result = MODEL.add_views([1, 4, 2, 5, 3, 6], (0, (1, 2)), [1] * 6, (0, (3, 1)),
                                 [None] * 8, (0, (4, 1)), 2, 3)
        self.assertEqual(result, [2, 3, 4, None, 5, 6, 7, None])

    def test_nonzero_base_and_padded_output(self):
        result = MODEL.add_views([9, 1, 2, 9, 9, 3, 4, 9], (1, (4, 1)), [0, 1, 2, 3], (0, (2, 1)),
                                 [None] * 8, (1, (4, 1)), 2, 2)
        self.assertEqual(result, [None, 1, 3, None, None, 5, 7, None])

    def test_distinct_axis_strides(self):
        self.assertEqual(MODEL.address(1, 2, 0, (3, 1)), 5)
        self.assertEqual(MODEL.address(1, 2, 1, (1, 2)), 6)


if __name__ == "__main__":
    unittest.main()
