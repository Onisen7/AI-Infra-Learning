from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from compare_ir import compare, execute_i64, verified_module


class CompareIRTests(unittest.TestCase):
    def test_constant_fold_changes_ir_and_preserves_value(self):
        before, after, value = compare("2 + 3 * 4", {})
        self.assertIn("mul i64", before)
        self.assertIn("ret i64 14", after)
        self.assertEqual(value, 14)

    def test_parameters_and_wraparound(self):
        for number, expected in ((-5, -4), ((1 << 63) - 1, -(1 << 63))):
            with self.subTest(number=number):
                self.assertEqual(compare("x + 1", {"x": number})[2], expected)

    def test_verifier_does_not_detect_a_wrong_constant(self):
        wrong = "define i64 @calc() { ret i64 15 }"
        self.assertIsNotNone(verified_module(wrong))
        self.assertEqual(execute_i64(wrong, "calc", ()), 15)
        self.assertNotEqual(execute_i64(wrong, "calc", ()), compare("2 + 3 * 4", {})[2])

    def test_jit_rejects_a_mismatched_argument_count(self):
        with self.assertRaisesRegex(ValueError, "signature"):
            execute_i64("define i64 @calc(i64 %x) { ret i64 %x }", "calc", ())


if __name__ == "__main__":
    unittest.main()
