import csv
import importlib.util
import io
from pathlib import Path
import unittest

PATH = Path(__file__).resolve().parents[1] / "examples" / "select_config.py"
SPEC = importlib.util.spec_from_file_location("day20_select_config", PATH)
MODEL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODEL)


def fixture_rows():
    return [
        [mode, *shape, latency, 1.0, 0.0]
        for shape in sorted(MODEL.SHAPES)
        for mode, latency in (("tiled_8", 4.0), ("register_4", 2.0), ("register_2", 2.0), ("tiled_16", 3.0))
    ]


def format_csv(rows):
    stream = io.StringIO()
    csv.writer(stream).writerows([MODEL.FIELDS, *rows])
    stream.seek(0)
    return stream


class SelectConfigTests(unittest.TestCase):
    def test_complete_table_ranks_independently_and_breaks_tie(self):
        rows = fixture_rows()
        target = tuple(rows[0][1:4])
        rows[0][4] = 1.0
        results = MODEL.rank_candidates(format_csv(rows))
        self.assertEqual(results[target][0], ("tiled_8", 1.0))
        for shape in MODEL.SHAPES - {target}:
            self.assertEqual(results[shape][:2], [("register_2", 2.0), ("register_4", 2.0)])

    def test_incomplete_or_duplicate_tables_are_rejected(self):
        rows = fixture_rows()
        with self.assertRaisesRegex(ValueError, "is missing"):
            MODEL.rank_candidates(format_csv(rows[1:]))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            MODEL.rank_candidates(format_csv([*rows, rows[0]]))

    def test_unmeasured_or_nonfinite_results_are_rejected(self):
        for invalid in ("", float("nan"), -1):
            rows = fixture_rows()
            rows[0][4] = invalid
            with self.assertRaises(ValueError):
                MODEL.rank_candidates(format_csv(rows))


if __name__ == "__main__":
    unittest.main()
