import importlib.util
from pathlib import Path
import unittest

PATH = Path(__file__).resolve().parents[1] / "examples" / "key_model.py"
SPEC = importlib.util.spec_from_file_location("day27_key_model", PATH)
MODEL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODEL)


class KeyTests(unittest.TestCase):
    def test_grid_depends_on_candidate_block(self):
        self.assertEqual([MODEL.launch_grid(513, block) for block in (128, 256, 512)], [5, 3, 2])

    def test_each_exact_size_has_its_own_winner(self):
        results = MODEL.cache_choices([(5, 128, 4, 2), (5, 256, 4, 1), (6, 128, 4, 1), (6, 256, 4, 2)])
        self.assertEqual(results, {5: (256, 4), 6: (128, 4)})

    def test_duplicate_latencies_use_stable_tie_in_teaching_table(self):
        self.assertEqual(MODEL.cache_choices([(5, 256, 4, 1), (5, 128, 4, 1)]), {5: (128, 4)})
        with self.assertRaises(ValueError):
            MODEL.launch_grid(1, 0)


if __name__ == "__main__":
    unittest.main()
