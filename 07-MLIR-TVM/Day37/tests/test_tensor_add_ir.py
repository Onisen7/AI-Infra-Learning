from importlib.util import find_spec
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from tensor_add_ir import emit_add, parse_literal


class AddIRTests(unittest.TestCase):
    def test_small_rectangular_ir_preserves_shape_and_operation(self):
        a = parse_literal("[[1,2,3],[4,5,6]]")
        text = emit_add(a, a)
        self.assertIn("tensor<2x3xf32>", text)
        self.assertIn("arith.addf %a, %b", text)
        self.assertIn("dense<[[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]]>", text)

    def test_equal_element_count_does_not_satisfy_shape(self):
        a = parse_literal("[[1,2]]")
        b = parse_literal("[[1],[2]]")
        with self.assertRaisesRegex(ValueError, "matching shapes"):
            emit_add(a, b)

    @unittest.skipUnless(find_spec("iree"), "optional IREE MLIR verifier")
    def test_real_ir_verifies_and_bad_return_type_fails(self):
        from mlir_support import verify_mlir
        a = parse_literal("[[1],[2]]")
        text = emit_add(a, a)
        self.assertIn("func.func @add", verify_mlir(text))
        with self.assertRaises(ValueError):
            verify_mlir(text.replace("return %sum : tensor<2x1xf32>", "return %sum : tensor<1x2xf32>"))


if __name__ == "__main__":
    unittest.main()
