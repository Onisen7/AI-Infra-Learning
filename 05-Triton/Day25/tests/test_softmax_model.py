import importlib.util
import math
from pathlib import Path
import unittest

PATH = Path(__file__).resolve().parents[1] / "examples" / "softmax_model.py"
SPEC = importlib.util.spec_from_file_location("day25_softmax_model", PATH)
MODEL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODEL)


class StableSoftmaxTests(unittest.TestCase):
    def test_large_logits_remain_finite(self):
        values = MODEL.stable_softmax([1000, 1001, 999])
        self.assertTrue(all(math.isfinite(value) and value >= 0 for value in values))
        self.assertAlmostEqual(sum(values), 1)
        self.assertGreater(values[1], values[0])

    def test_negative_shift_does_not_change_probabilities(self):
        small = [0, 1, -2]
        self.assertEqual(MODEL.stable_softmax(small), MODEL.stable_softmax([x - 1000 for x in small]))

    def test_long_uniform_and_singleton_rows(self):
        values = MODEL.stable_softmax([-1000] * 2049)
        self.assertAlmostEqual(math.fsum(values), 1)
        self.assertEqual(len(values), 2049)
        self.assertEqual(MODEL.stable_softmax([1000]), [1])

    def test_rejects_empty_and_nan(self):
        for values in ([], [float("nan"), 0]):
            with self.assertRaises(ValueError):
                MODEL.stable_softmax(values)


if __name__ == "__main__":
    unittest.main()
