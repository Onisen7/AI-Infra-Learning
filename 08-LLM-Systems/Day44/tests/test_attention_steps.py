from pathlib import Path
import sys
import unittest

import torch
from torch.nn.functional import scaled_dot_product_attention

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from attention_steps import attention


class AttentionTests(unittest.TestCase):
    def test_causal_first_row_copies_only_first_value(self):
        q = torch.eye(2)
        v = torch.tensor([[2.,0.],[0.,4.]])
        weights, result = attention(q, q, v, causal=True)
        torch.testing.assert_close(weights[0], torch.tensor([1.,0.]))
        torch.testing.assert_close(result[0], v[0])
        torch.testing.assert_close(weights.sum(-1), torch.ones(2))

    def test_causal_and_full_agree_with_pytorch(self):
        q = torch.tensor([[1.,0.],[1.,2.],[0.,-1.]], dtype=torch.float64)
        v = torch.tensor([[2.],[-2.],[3.]], dtype=q.dtype)
        for causal in (False, True):
            _, output = attention(q, q, v, causal=causal)
            expected = scaled_dot_product_attention(q[None,None], q[None,None], v[None,None],
                                                    dropout_p=0.0, is_causal=causal)[0,0]
            torch.testing.assert_close(output, expected)

    def test_bad_or_empty_shape_is_explicit(self):
        with self.assertRaises(ValueError):
            attention(torch.empty(0,2), torch.empty(0,2), torch.empty(0,2), causal=True)
        with self.assertRaises(ValueError):
            attention(torch.ones(2,2), torch.ones(2,1), torch.ones(2,2), causal=True)


if __name__ == "__main__":
    unittest.main()
