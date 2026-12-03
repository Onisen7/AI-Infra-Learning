import importlib.util
from pathlib import Path
import unittest

MODEL_PATH = Path(__file__).resolve().parents[1] / "examples" / "alignment_model.py"
SPEC = importlib.util.spec_from_file_location("day18_alignment_model", MODEL_PATH)
MODEL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODEL)


class AlignmentModelTests(unittest.TestCase):
    def test_ideal_sectors(self):
        self.assertEqual(len(MODEL.sector_ids(32, 1, 0)), 4)
        self.assertEqual(len(MODEL.sector_ids(32, 1, 1)), 5)
        self.assertEqual(len(MODEL.sector_ids(32, 4, 0)), 16)

    def test_vector_and_tail_cover_each_index_once(self):
        for count in (0, 1, 4, 7, 513):
            groups = MODEL.groups(count)
            self.assertEqual([i for group in groups for i in group], list(range(count)))
            self.assertTrue(all(len(group) == 4 for group in groups[:-1]))

    def test_padding_and_offset_stay_unchanged(self):
        self.assertEqual(MODEL.transform([-2, 0, 3], stride=3, offset=1),
                         [None, -1, None, None, 1, None, None, 4])

    def test_invalid_stride(self):
        with self.assertRaises(ValueError):
            MODEL.sector_ids(32, 0, 0)


if __name__ == "__main__":
    unittest.main()
