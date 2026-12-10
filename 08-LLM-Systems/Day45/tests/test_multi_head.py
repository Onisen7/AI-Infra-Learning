from pathlib import Path
import sys
import unittest

import torch

PHASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PHASE / "Day44" / "examples"))
sys.path.insert(0, str(PHASE / "Day45" / "examples"))
from attention_steps import attention
from multi_head import causal_attention, merge_heads, split_heads


class MultiHeadTests(unittest.TestCase):
    def test_split_and_merge_keep_batch_time_identity(self):
        original = torch.arange(24).reshape(2,3,4)
        heads = split_heads(original, 2)
        self.assertEqual(heads.shape, (2,2,3,2))
        torch.testing.assert_close(heads[1,1,2], original[1,2,2:])
        torch.testing.assert_close(merge_heads(heads), original)

    def test_sdpa_matches_independent_head_reference(self):
        q = torch.arange(24, dtype=torch.float64).reshape(2,3,4) / 8
        v = torch.flip(q, dims=(1,))
        expected = torch.empty_like(q)
        for b in range(2):
            for offset in (0, 2):
                region = slice(offset, offset + 2)
                _, expected[b, :, region] = attention(q[b,:,region], q[b,:,region], v[b,:,region], causal=True)
        torch.testing.assert_close(causal_attention(q, q, v, 2), expected)

    def test_invalid_head_width(self):
        with self.assertRaisesRegex(ValueError, "dividing"):
            split_heads(torch.empty(2,3,5), 2)


if __name__ == "__main__":
    unittest.main()
