from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from tvm_tile import run, schedule


class TVMScheduleTests(unittest.TestCase):
    def test_nondivisible_loop_generates_a_guard(self):
        self.assertIn("T.where(", schedule(2, 5, 4).script())

    def test_native_results_agree_on_singleton_and_tail_cases(self):
        for shape in ((1, 1), (2, 5)):
            _, plain, _ = run(*shape, 0)
            _, tiled, _ = run(*shape, 4)
            np.testing.assert_array_equal(plain, tiled)

    def test_invalid_tile_is_explicit(self):
        with self.assertRaisesRegex(ValueError, "nonnegative"):
            schedule(1, 8, -4)


if __name__ == "__main__":
    unittest.main()
