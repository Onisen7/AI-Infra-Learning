"""Count longest matching token prefixes in a teaching trie."""

from dataclasses import dataclass, field


@dataclass
class Node:
    children: dict[int, "Node"] = field(default_factory=dict)


class PrefixCache:
    def __init__(self):
        self.root = Node()

    def match(self, tokens: tuple[int, ...]) -> int:
        node = self.root
        for index, token in enumerate(tokens):
            if token not in node.children:
                return index
            node = node.children[token]
        return len(tokens)

    def remember(self, tokens: tuple[int, ...]) -> None:
        node = self.root
        for token in tokens:
            node = node.children.setdefault(token, Node())


if __name__ == "__main__":
    cache = PrefixCache()
    for item in ((2,5,8,9), (2,5,4), (2,5,8), (7,5,8,9)):
        hit = cache.match(item)
        print(item, "reused positions", hit, "new positions", len(item)-hit)
        cache.remember(item)
