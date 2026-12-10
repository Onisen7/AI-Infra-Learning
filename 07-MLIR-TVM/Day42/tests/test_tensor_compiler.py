from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from tensor_compiler import compile_graph, parse_literal, run_graph


class CompilerTests(unittest.TestCase):
    def test_identity_and_relu_distinguish_negative_values(self):
        matrix = parse_literal("[[-3,1,2],[5,0,-7]]")
        ir, identity = run_graph(matrix, (1,-2,3), "identity")
        relu_ir, relu = run_graph(matrix, (1,-2,3), "relu")
        self.assertNotIn("arith.maximumf", ir)
        self.assertIn("arith.maximumf", relu_ir)
        np.testing.assert_array_equal(identity, [[-2,-1,5],[6,-2,-4]])
        np.testing.assert_array_equal(relu, [[0,0,5],[6,0,0]])

    def test_single_column_reuses_the_bias(self):
        _, result = run_graph(parse_literal("[[-3],[2],[4]]"), (1,), "relu")
        np.testing.assert_array_equal(result, [[0],[3],[5]])

    def test_compile_checks_shape_and_activation(self):
        with self.assertRaisesRegex(ValueError, "bias length"):
            compile_graph((2,3), 2, "relu")
        with self.assertRaisesRegex(ValueError, "unsupported activation"):
            compile_graph((2,3), 3, "softmax")


if __name__ == "__main__":
    unittest.main()
