"""A one-block decoder used for local forward, training, and cache labs."""

from pathlib import Path
import sys

import torch
from torch import nn
from torch.nn import functional as F

PHASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PHASE / "Day45" / "examples"))
from multi_head import merge_heads, split_heads


class TinyGPT(nn.Module):
    def __init__(self, vocabulary: int, context: int, width: int = 16, heads: int = 2):
        super().__init__()
        if min(vocabulary, context, width, heads) < 1 or width % heads:
            raise ValueError("positive dimensions are required and heads must divide width")
        self.context = context
        self.heads = heads
        self.tokens = nn.Embedding(vocabulary, width)
        self.positions = nn.Embedding(context, width)
        self.attention_norm = nn.LayerNorm(width)
        self.qkv = nn.Linear(width, 3 * width)
        self.attention_out = nn.Linear(width, width)
        self.mlp_norm = nn.LayerNorm(width)
        self.mlp = nn.Sequential(nn.Linear(width, 2 * width), nn.GELU(), nn.Linear(2 * width, width))
        self.final_norm = nn.LayerNorm(width)
        self.readout = nn.Linear(width, vocabulary)

    def embed(self, ids: torch.Tensor, offset: int = 0) -> torch.Tensor:
        if ids.ndim != 2 or ids.dtype != torch.long or ids.shape[1] < 1:
            raise ValueError("expected nonempty int64 IDs with shape [B,T]")
        end = offset + ids.shape[1]
        if offset < 0 or end > self.context:
            raise ValueError("positions exceed context window")
        return self.tokens(ids) + self.positions(torch.arange(offset, end, device=ids.device))

    def attention_inputs(self, hidden: torch.Tensor):
        return tuple(split_heads(x, self.heads) for x in self.qkv(self.attention_norm(hidden)).chunk(3, dim=-1))

    def finish(self, hidden: torch.Tensor, attended: torch.Tensor) -> torch.Tensor:
        hidden = hidden + self.attention_out(merge_heads(attended))
        hidden = hidden + self.mlp(self.mlp_norm(hidden))
        return self.readout(self.final_norm(hidden))

    def forward(self, ids: torch.Tensor) -> torch.Tensor:
        hidden = self.embed(ids)
        q, k, v = self.attention_inputs(hidden)
        attended = F.scaled_dot_product_attention(q, k, v, dropout_p=0.0, is_causal=True)
        return self.finish(hidden, attended)


def next_token_loss(logits: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
    if logits.ndim != 3 or logits.shape[:-1] != targets.shape:
        raise ValueError("logits [B,T,V] must align with targets [B,T]")
    return F.cross_entropy(logits.flatten(0, 1), targets.flatten())


if __name__ == "__main__":
    torch.manual_seed(7)
    model = TinyGPT(vocabulary=4, context=4)
    inputs = torch.tensor([[0, 1, 2]])
    targets = torch.tensor([[1, 2, 3]])
    logits = model(inputs)
    loss = next_token_loss(logits, targets)
    loss.backward()
    print("logits", tuple(logits.shape), "loss", round(loss.item(), 5))
