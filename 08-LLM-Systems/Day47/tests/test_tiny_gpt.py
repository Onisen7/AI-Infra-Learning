from math import log
from pathlib import Path
import sys
import unittest

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from tiny_gpt import TinyGPT, next_token_loss


class TinyGPTTests(unittest.TestCase):
    def test_uniform_logits_have_expected_loss(self):
        logits = torch.zeros(2,3,4)
        targets = torch.tensor([[1,2,3],[0,2,1]])
        self.assertAlmostEqual(next_token_loss(logits, targets).item(), log(4), places=6)

    def test_forward_backward_and_causal_dependency(self):
        torch.manual_seed(7)
        model = TinyGPT(4, 4)
        output = model(torch.tensor([[0, 1, 2]]))
        alternate = model(torch.tensor([[0, 1, 3]]))
        self.assertEqual(output.shape, (1,3,4))
        torch.testing.assert_close(output[:, :2], alternate[:, :2])
        next_token_loss(output, torch.tensor([[1,2,3]])).backward()
        self.assertTrue(torch.isfinite(model.readout.weight.grad).all())

    def test_bad_targets_and_context(self):
        model = TinyGPT(4, 2)
        with self.assertRaisesRegex(ValueError, "context"):
            model(torch.tensor([[1,2,3]]))
        with self.assertRaisesRegex(ValueError, "align"):
            next_token_loss(torch.zeros(2,3,4), torch.zeros(2,2,dtype=torch.long))


if __name__ == "__main__":
    unittest.main()
