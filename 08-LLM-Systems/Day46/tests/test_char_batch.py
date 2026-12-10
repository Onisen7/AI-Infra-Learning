from pathlib import Path
import sys
import unittest

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from char_batch import Vocabulary, make_batch


class TrainingBatchTests(unittest.TestCase):
    def test_round_trip_and_stable_order(self):
        vocabulary = Vocabulary.from_text("baca")
        self.assertEqual(vocabulary.characters, "abc")
        self.assertEqual(vocabulary.decode(vocabulary.encode("baca")), "baca")
        with self.assertRaises(ValueError):
            vocabulary.decode([-1])

    def test_shift_and_last_window(self):
        x, y = make_batch(list(range(6)), [0, 2], 3)
        torch.testing.assert_close(x, torch.tensor([[0,1,2], [2,3,4]]))
        torch.testing.assert_close(y, torch.tensor([[1,2,3], [3,4,5]]))

    def test_incomplete_windows_are_explicit_errors(self):
        for starts in ([], [-1], [3]):
            with self.assertRaises(ValueError):
                make_batch(list(range(6)), starts, 3)


if __name__ == "__main__":
    unittest.main()
