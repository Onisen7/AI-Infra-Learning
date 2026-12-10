from importlib.util import find_spec
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from emit_ir import emit_function, parse


class IRTests(unittest.TestCase):
    def test_producers_precede_consumers(self):
        result = emit_function(parse("2 + 3 * 4"))
        self.assertIn("  %v0 = mul i64 3, 4\n  %v1 = add i64 2, %v0\n  ret i64 %v1", result)

    def test_parameters_and_negation(self):
        result = emit_function(parse("-tile"), ("tile",))
        self.assertIn("define i64 @calc(i64 %arg0)", result)
        self.assertIn("sub i64 0, %arg0", result)

    def test_missing_or_duplicate_parameter(self):
        with self.assertRaisesRegex(ValueError, "unknown parameter"):
            emit_function(parse("x+1"))
        with self.assertRaisesRegex(ValueError, "unique"):
            emit_function(parse("x"), ("x", "x"))

    @unittest.skipUnless(find_spec("llvmlite"), "optional LLVM verifier")
    def test_native_llvm_verifier_accepts_baseline_and_boundary(self):
        from llvm_support import verified_module
        for expression, names in (("2 + 3 * 4", ()), ("9223372036854775807 + 1", ()), ("-x*2", ("x",))):
            with self.subTest(expression=expression):
                self.assertIsNotNone(verified_module(emit_function(parse(expression), names)))


if __name__ == "__main__":
    unittest.main()
