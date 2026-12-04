import csv
import importlib.util
import io
from pathlib import Path
import unittest

PATH = Path(__file__).resolve().parents[1] / "examples" / "stage_review.py"
SPEC = importlib.util.spec_from_file_location("day21_stage_review", PATH)
REVIEW = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(REVIEW)


def csv_stream(rows):
    stream = io.StringIO()
    csv.writer(stream).writerows([REVIEW.SELECT.FIELDS, *rows])
    stream.seek(0)
    return stream


def search_rows():
    return [
        [mode, *shape, latency, 1, 0]
        for shape in sorted(REVIEW.SELECT.SHAPES)
        for mode, latency in (("register_2", 2), ("register_4", 3), ("tiled_8", 4), ("tiled_16", 5))
    ]


class StageReviewTests(unittest.TestCase):
    def test_comparison_keeps_only_matching_shapes_and_regression(self):
        baseline = [
            ["naive", 127, 251, 65, 6, 1, 0],
            ["naive", 256, 256, 256, 1, 1, 0],
        ]
        results = REVIEW.compare(csv_stream(baseline), csv_stream(search_rows()))
        self.assertEqual([row[:3] for row in results], [(127, 251, 65), (256, 256, 256)])
        self.assertEqual([row[-1] for row in results], [3.0, 0.5])

    def test_incomplete_baseline_rejected(self):
        with self.assertRaisesRegex(ValueError, "must cover both"):
            REVIEW.compare(csv_stream([["naive", 127, 251, 65, 6, 1, 0]]), csv_stream(search_rows()))

    def test_incomplete_candidate_table_rejected(self):
        baseline = [["naive", *shape, 6, 1, 0] for shape in REVIEW.BASELINE_SHAPES]
        with self.assertRaisesRegex(ValueError, "is missing"):
            REVIEW.compare(csv_stream(baseline), csv_stream(search_rows()[1:]))


if __name__ == "__main__":
    unittest.main()
