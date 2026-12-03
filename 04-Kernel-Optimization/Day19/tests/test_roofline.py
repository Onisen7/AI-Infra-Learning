import importlib.util
from pathlib import Path
import unittest

MODEL_PATH = Path(__file__).resolve().parents[1] / "examples" / "roofline.py"
SPEC = importlib.util.spec_from_file_location("day19_roofline", MODEL_PATH)
MODEL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODEL)


class RooflineTests(unittest.TestCase):
    def test_gemm_estimate_and_units(self):
        self.assertEqual(MODEL.gemm_work(256, 256, 256), 33554432)
        self.assertEqual(MODEL.ideal_matrix_bytes(256, 256, 256), 786432)
        calculated = MODEL.roofline(2000000, 1000000, 100, 10, measured_ms=0.5)
        self.assertEqual(calculated["achieved_gflops"], 4)
        self.assertEqual(calculated["flops_per_byte"], 2)
        self.assertEqual(calculated["ridge_flops_per_byte"], 10)
        self.assertEqual(calculated["roof_gflops"], 20)
        self.assertEqual(calculated["limiting_ceiling"], "memory")

    def test_compute_ceiling(self):
        result = MODEL.roofline(4000, 100, 100, 10)
        self.assertEqual(result["roof_gflops"], 100)
        self.assertEqual(result["limiting_ceiling"], "compute")
        self.assertNotIn("achieved_gflops", result)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            MODEL.gemm_work(0, 256, 256)
        with self.assertRaises(ValueError):
            MODEL.roofline(100, 20, 10, 2, measured_ms=float("nan"))
        with self.assertRaises(ValueError):
            MODEL.roofline(100, 0, 10, 2)


if __name__ == "__main__":
    unittest.main()
