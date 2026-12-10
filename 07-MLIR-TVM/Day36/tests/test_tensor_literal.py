from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from tensor_literal import parse_literal


class LiteralTests(unittest.TestCase):
    def test_equal_flat_data_can_have_different_shapes(self):
        wide = parse_literal("[[1,2,3],[4,5,6]]")
        tall = parse_literal("[[1,2],[3,4],[5,6]]")
        self.assertEqual(wide.flat(), tall.flat())
        self.assertEqual(wide.shape, (2, 3))
        self.assertEqual(tall.shape, (3, 2))

    def test_ragged_shape_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "row 1: expected 3 columns"):
            parse_literal("[[1,2,3],[4]]")

    def test_empty_rank_boolean_and_range(self):
        for source in ("[]", "[[]]", "[1,2]", "[[true]]", "[[16777217]]"):
            with self.subTest(source=source), self.assertRaises(ValueError):
                parse_literal(source)


if __name__ == "__main__":
    unittest.main()
