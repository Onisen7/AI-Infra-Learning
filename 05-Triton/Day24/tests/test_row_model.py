import importlib.util
from pathlib import Path
import unittest

PATH = Path(__file__).resolve().parents[1] / "examples" / "row_model.py"
SPEC = importlib.util.spec_from_file_location("day24_row_model", PATH)
MODEL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODEL)


class RowModelTests(unittest.TestCase):
    def test_tail_is_excluded_from_denominator(self):
        self.assertEqual(MODEL.center_row([1, 4, 7], 4), (4.0, [-3.0, 0.0, 3.0]))

    def test_signed_and_single_element_rows(self):
        self.assertEqual(MODEL.center_row([-3, -1, 1, 3], 4), (0, [-3, -1, 1, 3]))
        self.assertEqual(MODEL.center_row([5], 8), (5, [0]))

    def test_constant_rows_and_invalid_shapes(self):
        self.assertEqual(MODEL.center_row([-2] * 33, 64), (-2, [0] * 33))
        for values, block in (([], 8), ([1, 2], 1)):
            with self.assertRaises(ValueError):
                MODEL.center_row(values, block)


if __name__ == "__main__":
    unittest.main()
