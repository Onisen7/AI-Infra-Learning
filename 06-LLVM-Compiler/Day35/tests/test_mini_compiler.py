from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from mini_compiler import parse_program, run


class MiniCompilerTests(unittest.TestCase):
    def test_plain_expression(self):
        self.assertEqual(run("2 + 3 * 4", {})[2], 14)

    def test_condition_and_both_branches(self):
        source = "ifneg x-1 then -x+2 else x*3"
        for value, expected in ((-3, 5), (0, 2), (1, 3), (2, 6)):
            with self.subTest(value=value):
                raw, _, result = run(source, {"x": value})
                self.assertIn("phi i64", raw)
                self.assertEqual(result, expected)

    def test_missing_delimiter_and_unbound_name(self):
        with self.assertRaisesRegex(ValueError, "expected else"):
            parse_program("ifneg x then 0")
        with self.assertRaisesRegex(ValueError, "unknown parameter: y"):
            run("ifneg x then y else 0", {"x": 1})


if __name__ == "__main__":
    unittest.main()
