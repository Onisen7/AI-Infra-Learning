from pathlib import Path
import sys
import unittest

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from kv_cache import TinyGPT, decode, prefill


class CacheTests(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(7)
        self.model = TinyGPT(8, context=6, width=8).eval()

    def test_batch_decode_matches_every_full_prefix(self):
        prefix = torch.tensor([[0,1],[2,3]])
        logits, cache = prefill(self.model, prefix)
        torch.testing.assert_close(logits, self.model(prefix))
        for chosen in ([[4],[5]], [[6],[7]]):
            token = torch.tensor(chosen)
            cached, cache = decode(self.model, token, cache)
            prefix = torch.cat((prefix, token), dim=1)
            torch.testing.assert_close(cached, self.model(prefix)[:, -1:], rtol=1e-5, atol=1e-6)

    def test_bytes_and_bounds(self):
        _, cache = prefill(self.model, torch.zeros(1,3,dtype=torch.long))
        self.assertEqual(cache.key.shape, (1,2,3,4))
        self.assertEqual(cache.bytes, 192)
        with self.assertRaisesRegex(ValueError, "exactly one"):
            decode(self.model, torch.zeros(1,2,dtype=torch.long), cache)

    def test_context_overflow(self):
        _, cache = prefill(self.model, torch.zeros(1,6,dtype=torch.long))
        with self.assertRaisesRegex(ValueError, "context"):
            decode(self.model, torch.zeros(1,1,dtype=torch.long), cache)


if __name__ == "__main__":
    unittest.main()
