"""Overfit a known text on CPU and decode one character at a time."""

import argparse
from pathlib import Path
import sys

import torch

PHASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PHASE / "Day46" / "examples"))
sys.path.insert(0, str(PHASE / "Day47" / "examples"))
from char_batch import Vocabulary, make_batch
from tiny_gpt import TinyGPT, next_token_loss


def train_demo(steps: int):
    if steps < 1:
        raise ValueError("step count must be positive")
    text = "abcd" * 16
    vocabulary = Vocabulary.from_text(text)
    context = 8
    x, y = make_batch(vocabulary.encode(text), [0,1,2,3], context)
    torch.manual_seed(7)
    model = TinyGPT(len(vocabulary.characters), context)
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.02)
    with torch.no_grad():
        initial = next_token_loss(model(x), y).item()
    for _ in range(steps):
        optimizer.zero_grad(set_to_none=True)
        loss = next_token_loss(model(x), y)
        loss.backward()
        optimizer.step()
    model.eval()
    with torch.no_grad():
        final = next_token_loss(model(x), y).item()
    return model, vocabulary, initial, final


@torch.inference_mode()
def greedy(model: TinyGPT, prompt: torch.Tensor, new_tokens: int) -> torch.Tensor:
    if prompt.ndim != 2 or prompt.shape[1] == 0 or new_tokens < 0:
        raise ValueError("expected a nonempty [B,T] prompt and nonnegative token count")
    result = prompt
    for _ in range(new_tokens):
        logits = model(result[:, -model.context:])
        next_id = logits[:, -1, :].argmax(dim=-1, keepdim=True)
        result = torch.cat((result, next_id), dim=1)
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--steps", type=int, default=40)
    args = cli.parse_args()
    torch.set_num_threads(1)
    model, vocab, initial, final = train_demo(args.steps)
    prompt = torch.tensor([vocab.encode("ab")], dtype=torch.long)
    output = greedy(model, prompt, 6)
    print(f"training loss {initial:.6f} -> {final:.6f}")
    print(vocab.decode(output[0].tolist()))


if __name__ == "__main__":
    main()
