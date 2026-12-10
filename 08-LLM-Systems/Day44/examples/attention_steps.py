"""Expose calculation steps for a small single-head self-attention."""

from math import sqrt

import torch


def attention(q: torch.Tensor, k: torch.Tensor, v: torch.Tensor, *, causal: bool):
    if q.ndim != 2 or q.shape != k.shape or v.ndim != 2 or v.shape[0] != q.shape[0]:
        raise ValueError("expected Q and K [T,D] and V [T,Dv]")
    time, width = q.shape
    if min(time, width, v.shape[1]) < 1:
        raise ValueError("attention dimensions must be positive")
    scores = (q @ k.transpose(0, 1)) / sqrt(width)
    if causal:
        keep = torch.ones((time, time), dtype=torch.bool, device=q.device).tril()
        scores = scores.masked_fill(~keep, -torch.inf)
    weights = torch.softmax(scores, dim=-1)
    return weights, weights @ v


if __name__ == "__main__":
    q = torch.eye(2, dtype=torch.float64)
    v = torch.tensor([[2., 0.], [0., 4.]], dtype=q.dtype)
    for causal in (False, True):
        weights, result = attention(q, q, v, causal=causal)
        print("causal", causal, "\nweights", weights, "\noutput", result)
