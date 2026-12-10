"""Trace token IDs through a PyTorch lookup and a small projection."""

import torch


def project_tokens(ids: torch.Tensor, table: torch.Tensor, projection: torch.Tensor):
    if ids.ndim != 2 or ids.dtype != torch.int64:
        raise ValueError("ids must have shape [batch, time] and dtype int64")
    if table.ndim != 2 or projection.ndim != 2 or table.shape[1] != projection.shape[1]:
        raise ValueError("embedding and projection feature widths must match")
    embedded = torch.nn.functional.embedding(ids, table)
    return embedded, torch.nn.functional.linear(embedded, projection)


def demo():
    ids = torch.tensor([[2, 0], [1, 2]], dtype=torch.int64)
    table = torch.tensor([[1, 0, 2], [0, 1, 1], [2, 1, 0]], dtype=torch.float32)
    projection = torch.tensor([[1, 0, 1], [0, 1, 1]], dtype=torch.float32)
    embedded, logits = project_tokens(ids, table, projection)
    time_first = embedded.transpose(0, 1)
    print("ids", tuple(ids.shape), "\n", ids)
    print("embedded", tuple(embedded.shape), "stride", embedded.stride(), "\n", embedded)
    print("time-first", tuple(time_first.shape), "stride", time_first.stride())
    print("logits", tuple(logits.shape), "\n", logits)


if __name__ == "__main__":
    demo()
