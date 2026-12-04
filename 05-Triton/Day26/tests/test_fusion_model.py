import importlib.util
from pathlib import Path
import unittest

PATH = Path(__file__).resolve().parents[1] / "examples" / "fusion_model.py"
SPEC = importlib.util.spec_from_file_location("day26_fusion_model", PATH)
MODEL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODEL)


class FusionModelTests(unittest.TestCase):
    def test_fused_and_separate_match_around_relu_cutoff(self):
        values = [-2, -0.75, -0.5, -0.25, 0, 2]
        expected = [0, 0, 0, 0.125, 0.25, 1.25]
        self.assertEqual(MODEL.fused(values), expected)
        self.assertEqual(MODEL.separate(values), expected)

    def test_bytes_for_three_passes_and_one_pass(self):
        self.assertEqual(MODEL.global_bytes(257), {"separate": 6168, "fused": 2056})
        self.assertEqual(MODEL.global_bytes(0), {"separate": 0, "fused": 0})

    def test_rejects_negative_length(self):
        with self.assertRaises(ValueError):
            MODEL.global_bytes(-1)


if __name__ == "__main__":
    unittest.main()
