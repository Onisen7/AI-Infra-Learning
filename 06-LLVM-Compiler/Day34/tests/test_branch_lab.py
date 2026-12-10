from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from branch_lab import BRANCH_IR, execute_i64, reference
from llvm_support import verified_module


class BranchTests(unittest.TestCase):
    def test_signed_comparison_selects_the_expected_predecessor(self):
        for value, expected in ((-3, 5), (0, 1), (5, 6)):
            with self.subTest(value=value):
                self.assertEqual(execute_i64(BRANCH_IR, "calc", (value,)), expected)

    def test_paths_keep_i64_wrap_semantics(self):
        for value in (-(1 << 63), (1 << 63) - 1):
            self.assertEqual(execute_i64(BRANCH_IR, "calc", (value,)), reference(value))

    def test_phi_requires_all_incoming_edges(self):
        broken = BRANCH_IR.replace(", [ %r1, %other ]", "")
        with self.assertRaises(RuntimeError):
            verified_module(broken)


if __name__ == "__main__":
    unittest.main()
