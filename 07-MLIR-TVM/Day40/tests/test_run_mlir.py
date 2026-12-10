from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from run_mlir import parse_literal, run_bias_add


class RuntimeTests(unittest.TestCase):
    def test_native_results_for_rectangular_and_single_column(self):
        for text, bias, expected in (
            ("[[1,2,3],[4,5,6]]", (10,20,30), [[11,22,33],[14,25,36]]),
            ("[[2],[-3],[0]]", (-4,), [[-2],[-7],[-4]]),
        ):
            with self.subTest(text=text):
                result = run_bias_add(parse_literal(text), bias)
                np.testing.assert_array_equal(result, np.array(expected, dtype=np.float32))
                self.assertEqual(result.dtype, np.float32)

    def test_rounding_of_real_f32_arithmetic(self):
        self.assertEqual(run_bias_add(parse_literal("[[16777216]]"), (1,))[0, 0], 16777216)

    def test_invalid_bias_is_rejected_before_compilation(self):
        with self.assertRaisesRegex(ValueError, "bias width"):
            run_bias_add(parse_literal("[[1,2,3]]"), (10,20))


if __name__ == "__main__":
    unittest.main()
