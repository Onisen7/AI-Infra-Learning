from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from expr_parser import parse, prefix


class ParserTests(unittest.TestCase):
    def test_multiplication_is_nested_under_addition(self):
        self.assertEqual(prefix(parse("2 + 3 * 4")), "(+ 2 (* 3 4))")

    def test_parentheses_override_precedence(self):
        self.assertEqual(prefix(parse("(2 + 3) * 4")), "(* (+ 2 3) 4)")

    def test_subtraction_is_left_associative(self):
        self.assertEqual(prefix(parse("9 - 3 - 2")), "(- (- 9 3) 2)")

    def test_unary_minus_and_names(self):
        self.assertEqual(prefix(parse("-a * -(x + 1)")), "(* (neg a) (neg (+ x 1)))")

    def test_errors_preserve_position_and_reject_extra_input(self):
        for source, expected in (("2 +", "column 4: expected operand"),
                                 ("(2+3", "column 5: expected"),
                                 ("2 3", "column 3: expected EOF")):
            with self.subTest(source=source), self.assertRaisesRegex(ValueError, expected):
                parse(source)


if __name__ == "__main__":
    unittest.main()
