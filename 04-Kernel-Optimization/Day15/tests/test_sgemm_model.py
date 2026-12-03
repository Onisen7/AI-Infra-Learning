import importlib.util
from pathlib import Path
import unittest

PATH = Path(__file__).resolve().parents[1] / "examples" / "sgemm_model.py"
SPEC = importlib.util.spec_from_file_location("day15_sgemm_model", PATH)
MODEL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODEL)


class GemmModelTests(unittest.TestCase):
    def test_known_product(self):
        self.assertEqual(
            MODEL.row_major_gemm([1, 2, 3, 4, 5, 6], [7, 8, 9, 10, 11, 12], 2, 2, 3),
            [58, 64, 139, 154],
        )

    def test_rectangular_grid_with_both_tails(self):
        self.assertEqual(MODEL.output_coordinates(17, 23), {
            (row, col) for row in range(17) for col in range(23)
        })

    def test_identity_and_signed_inputs(self):
        a = [0.25, -1.5, 3, 0, 2, -4]
        self.assertEqual(MODEL.row_major_gemm(a, [1, 0, 0, 1], 3, 2, 2), a)

    def test_shape_mismatch(self):
        with self.assertRaises(ValueError):
            MODEL.row_major_gemm([1, 2, 3], [4], 1, 1, 3)


if __name__ == "__main__":
    unittest.main()
