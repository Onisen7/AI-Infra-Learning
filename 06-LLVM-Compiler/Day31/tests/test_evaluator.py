from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from evaluator import evaluate, parse, parse_bindings, signed_i64


class EvaluationTests(unittest.TestCase):
    def test_same_numbers_different_tree(self):
        self.assertEqual(evaluate(parse("2 + 3 * 4"), {}), 14)
        self.assertEqual(evaluate(parse("(2 + 3) * 4"), {}), 20)

    def test_binding_and_unary_minus(self):
        self.assertEqual(evaluate(parse("x * 3 - (-y)"), {"x": -2, "y": 5}), -1)
        self.assertEqual(parse_bindings(["x=-2", "tile_2=5"]), {"x": -2, "tile_2": 5})

    def test_signed_i64_wraps_addition_and_negation(self):
        self.assertEqual(evaluate(parse("9223372036854775807 + 1"), {}), -(1 << 63))
        self.assertEqual(evaluate(parse("-(9223372036854775808)"), {}), -(1 << 63))
        self.assertEqual(signed_i64(1 << 64), 0)

    def test_unbound_name_and_duplicate_binding(self):
        with self.assertRaisesRegex(ValueError, "unbound name: y"):
            evaluate(parse("x + y"), {"x": 3})
        with self.assertRaisesRegex(ValueError, "unique"):
            parse_bindings(["x=2", "x=3"])


if __name__ == "__main__":
    unittest.main()
