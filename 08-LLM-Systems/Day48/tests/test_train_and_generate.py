from pathlib import Path
import sys
import unittest

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from train_and_generate import greedy, train_demo


class TrainingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.previous_threads = torch.get_num_threads()
        torch.set_num_threads(1)
        cls.model, cls.vocab, cls.initial, cls.final = train_demo(40)

    @classmethod
    def tearDownClass(cls):
        torch.set_num_threads(cls.previous_threads)

    def test_training_reduces_same_batch_loss(self):
        self.assertLess(self.final, self.initial / 4)

    def test_greedy_decode_follows_the_sequence(self):
        input_ids = torch.tensor([self.vocab.encode("ab")])
        result = greedy(self.model, input_ids, 10)
        self.assertEqual(self.vocab.decode(result[0].tolist()), "abcdabcdabcd")

    def test_rejects_empty_prompt(self):
        with self.assertRaises(ValueError):
            greedy(self.model, torch.empty((1,0), dtype=torch.long), 2)


if __name__ == "__main__":
    unittest.main()
