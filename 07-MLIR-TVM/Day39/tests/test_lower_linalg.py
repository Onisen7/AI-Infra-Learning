from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from lower_linalg import emit_broadcast, lower
from mlir_support import verify_mlir


class LoweringTests(unittest.TestCase):
    def test_bufferization_and_loop_lowering_are_distinct_steps(self):
        source = emit_broadcast(2, 3)
        linalg = lower(source, "linalg")
        buffers = lower(source, "buffers")
        loops = lower(source, "loops")
        self.assertIn("linalg.generic", linalg)
        self.assertIn("tensor<2x3xf32>", linalg)
        self.assertIn("memref<2x3xf32", buffers)
        self.assertIn("linalg.generic", buffers)
        for operation in ("scf.for", "memref.load", "memref.store", "arith.addf"):
            self.assertIn(operation, verify_mlir(loops))
        self.assertNotIn("linalg.generic", loops)

    def test_new_shape_propagates_to_loops(self):
        text = lower(emit_broadcast(3, 5), "loops")
        self.assertIn("memref<3x5xf32", text)
        self.assertIn("arith.constant 5 : index", text)

    def test_tool_rejects_wrong_broadcast_axis(self):
        with self.assertRaises(ValueError):
            lower(emit_broadcast(2, 3).replace("dimensions = [0]", "dimensions = [1]"), "loops")


if __name__ == "__main__":
    unittest.main()
