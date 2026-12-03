import csv
import importlib.util
import io
from pathlib import Path
import unittest

PATH = Path(__file__).resolve().parents[1] / "examples" / "fusion_review.py"
SPEC = importlib.util.spec_from_file_location("day28_fusion_review", PATH)
MODEL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODEL)


def stream(modes, sizes=MODEL.SIZES):
    handle = io.StringIO()
    csv.writer(handle).writerows([
        MODEL.FIELDS,
        *[[mode, size, block, launches, 8 * launches * size, ms]
          for size in sizes for mode, block, launches, ms in modes],
    ])
    handle.seek(0)
    return handle


TRITON = [("separate", 256, 3, 3.0), ("fused", 256, 1, 2.0)]
CUDA = [("cuda_fused", 128, 1, 1.0)]


class FusionReviewTests(unittest.TestCase):
    def test_same_input_comparison(self):
        results = list(MODEL.compare(stream(TRITON), stream(CUDA)))
        self.assertEqual(results, [(size, 3.0, 2.0, 1.0, 1.5, 2.0) for size in MODEL.SIZES])

    def test_incomplete_and_mismatched_metadata(self):
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            list(MODEL.compare(stream(TRITON), stream(CUDA, sizes=MODEL.SIZES[:1])))
        with self.assertRaisesRegex(ValueError, "metadata mismatch"):
            list(MODEL.compare(stream(TRITON), stream([("cuda_fused", 256, 1, 1.0)])))

    def test_nan_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "positive and finite"):
            list(MODEL.compare(stream(TRITON), stream([("cuda_fused", 128, 1, float("nan"))])))


if __name__ == "__main__":
    unittest.main()
