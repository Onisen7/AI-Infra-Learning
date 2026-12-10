from pathlib import Path
import sys
import unittest

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from token_tensor import project_tokens


class TokenTensorTests(unittest.TestCase):
    def test_lookup_and_projection_match_manual_values(self):
        ids = torch.tensor([[2, 0], [1, 2]])
        table = torch.tensor([[1, 0, 2], [0, 1, 1], [2, 1, 0]], dtype=torch.float32)
        projection = torch.tensor([[1, 0, 1], [0, 1, 1]], dtype=torch.float32)
        embedded, logits = project_tokens(ids, table, projection)
        torch.testing.assert_close(embedded[0, 0], torch.tensor([2., 1., 0.]))
        torch.testing.assert_close(logits, torch.tensor([[[2., 1.], [3., 2.]], [[1., 2.], [2., 1.]]]))

    def test_batch_and_time_swap_changes_stride(self):
        tensor = torch.arange(12).reshape(2, 3, 2)
        view = tensor.transpose(0, 1)
        self.assertEqual(view.shape, (3, 2, 2))
        self.assertEqual(view.stride(), (2, 6, 1))
        self.assertEqual(view.data_ptr(), tensor.data_ptr())
        self.assertEqual(view[1, 0, 1].item(), tensor[0, 1, 1].item())

    def test_checks_ids_dtype_and_feature_width(self):
        with self.assertRaisesRegex(ValueError, "int64"):
            project_tokens(torch.zeros(2,2), torch.zeros(5,3), torch.zeros(2,3))
        with self.assertRaisesRegex(ValueError, "feature widths"):
            project_tokens(torch.zeros(2,2,dtype=torch.long), torch.zeros(5,3), torch.zeros(2,4))


if __name__ == "__main__":
    unittest.main()
