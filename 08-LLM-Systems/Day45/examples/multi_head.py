"""Trace batched head splitting and causal attention."""

import torch
from torch.nn.functional import scaled_dot_product_attention


def split_heads(tensor: torch.Tensor, heads: int) -> torch.Tensor:
    if tensor.ndim != 3 or heads < 1 or tensor.shape[-1] % heads:
        raise ValueError("expected [B,T,C] with a positive head count dividing C")
    batch, time, channels = tensor.shape
    return tensor.reshape(batch, time, heads, channels // heads).transpose(1, 2)


def merge_heads(tensor: torch.Tensor) -> torch.Tensor:
    batch, heads, time, width = tensor.shape
    return tensor.transpose(1, 2).reshape(batch, time, heads * width)


def causal_attention(q: torch.Tensor, k: torch.Tensor, v: torch.Tensor, heads: int) -> torch.Tensor:
    if q.shape != k.shape or q.shape != v.shape:
        raise ValueError("Q, K and V must have matching shape")
    q_heads, k_heads, v_heads = (split_heads(tensor, heads) for tensor in (q, k, v))
    output = scaled_dot_product_attention(q_heads, k_heads, v_heads, dropout_p=0.0, is_causal=True)
    return merge_heads(output)


if __name__ == "__main__":
    data = torch.arange(24, dtype=torch.float32).reshape(2, 3, 4) / 8
    heads = split_heads(data, 2)
    print("before", tuple(data.shape))
    print("heads", tuple(heads.shape))
    print("scores per head", (heads.shape[-2], heads.shape[-2]))
    print("after", tuple(causal_attention(data, data, data, 2).shape))
