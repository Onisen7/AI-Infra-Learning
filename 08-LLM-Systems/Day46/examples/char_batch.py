"""Build character IDs and adjacent next-token training batches."""

from dataclasses import dataclass

import torch


@dataclass(frozen=True)
class Vocabulary:
    characters: str

    @classmethod
    def from_text(cls, text: str):
        if not text:
            raise ValueError("vocabulary source must be nonempty")
        return cls("".join(sorted(set(text))))

    def encode(self, text: str) -> list[int]:
        lookup = {char: index for index, char in enumerate(self.characters)}
        return [lookup[char] for char in text]

    def decode(self, ids: list[int]) -> str:
        if any(not 0 <= value < len(self.characters) for value in ids):
            raise ValueError("ID out of vocabulary range")
        return "".join(self.characters[value] for value in ids)


def make_batch(tokens: list[int], starts: list[int], context: int):
    if context < 1 or not starts:
        raise ValueError("context and batch must be nonempty")
    if any(start < 0 or start + context >= len(tokens) for start in starts):
        raise ValueError("every window needs one extra target token")
    inputs = torch.tensor([tokens[i:i + context] for i in starts], dtype=torch.long)
    targets = torch.tensor([tokens[i + 1:i + context + 1] for i in starts], dtype=torch.long)
    return inputs, targets


if __name__ == "__main__":
    text = "abcdabcd"
    vocabulary = Vocabulary.from_text(text)
    x, y = make_batch(vocabulary.encode(text), [0, 2], 3)
    print("vocabulary", vocabulary.characters)
    print("inputs\n", x, "\ntargets\n", y)
