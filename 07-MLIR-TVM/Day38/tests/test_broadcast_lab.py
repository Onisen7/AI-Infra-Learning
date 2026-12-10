from importlib.util import find_spec
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from broadcast_lab import emit_broadcast, parse_literal, reference


class BroadcastTests(unittest.TestCase):
    def test_each_row_shares_bias(self):
        tensor = parse_literal("[[1,2,3],[4,5,6]]")
        self.assertEqual(reference(tensor, (10, 20, 30)), ((11, 22, 33), (14, 25, 36)))

    def test_checks_inner_axis_and_f32_rounding(self):
        with self.assertRaisesRegex(ValueError, "bias width"):
            reference(parse_literal("[[1,2,3],[4,5,6]]"), (1, 2))
        self.assertEqual(reference(parse_literal("[[16777216]]"), (1,)), ((16777216.0,),))

    @unittest.skipUnless(find_spec("iree"), "optional IREE MLIR verifier")
    def test_real_verifier_checks_expanded_dimension(self):
        from mlir_support import verify_mlir
        text = emit_broadcast(2, 3)
        self.assertIn("linalg.broadcast", verify_mlir(text))
        with self.assertRaises(ValueError):
            verify_mlir(text.replace("dimensions = [0]", "dimensions = [1]"))


if __name__ == "__main__":
    unittest.main()
