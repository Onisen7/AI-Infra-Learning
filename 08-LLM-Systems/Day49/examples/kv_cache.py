"""Compare full-prefix decoding with a one-block KV cache."""

from dataclasses import dataclass
from pathlib import Path
import sys

import torch
from torch.nn import functional as F

PHASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PHASE / "Day47" / "examples"))
from tiny_gpt import TinyGPT


@dataclass(frozen=True)
class Cache:
    key: torch.Tensor
    value: torch.Tensor

    @property
    def bytes(self) -> int:
        return self.key.numel() * self.key.element_size() + self.value.numel() * self.value.element_size()


@torch.inference_mode()
def prefill(model: TinyGPT, ids: torch.Tensor) -> tuple[torch.Tensor, Cache]:
    hidden = model.embed(ids)
    q, k, v = model.attention_inputs(hidden)
    attended = F.scaled_dot_product_attention(q, k, v, dropout_p=0.0, is_causal=True)
    return model.finish(hidden, attended), Cache(k, v)


@torch.inference_mode()
def decode(model: TinyGPT, token: torch.Tensor, cache: Cache) -> tuple[torch.Tensor, Cache]:
    if token.ndim != 2 or token.shape != (cache.key.shape[0], 1):
        raise ValueError("provide exactly one token per cached batch item")
    hidden = model.embed(token, offset=cache.key.shape[2])
    q, k, v = model.attention_inputs(hidden)
    updated = Cache(torch.cat((cache.key, k), dim=2), torch.cat((cache.value, v), dim=2))
    # The single query is the newest position. Every stored key is visible to it.
    attended = F.scaled_dot_product_attention(q, updated.key, updated.value, dropout_p=0.0)
    return model.finish(hidden, attended), updated


def main():
    torch.manual_seed(7)
    model = TinyGPT(8, context=8, width=8).eval()
    prefix = torch.tensor([[0,1,2]])
    logits, cache = prefill(model, prefix)
    torch.testing.assert_close(logits, model(prefix))
    print("prefill", tuple(cache.key.shape), "payload bytes", cache.bytes)
    for token in (3, 4):
        new_token = torch.tensor([[token]])
        logits, cache = decode(model, new_token, cache)
        prefix = torch.cat((prefix, new_token), dim=1)
        torch.testing.assert_close(logits, model(prefix)[:, -1:], rtol=1e-5, atol=1e-6)
        print("decode", tuple(cache.key.shape), "payload bytes", cache.bytes)


if __name__ == "__main__":
    main()
