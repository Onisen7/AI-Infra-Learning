"""A CPU model for allocating noncontiguous KV blocks to requests."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Request:
    tokens: int
    blocks: tuple[int, ...]


class BlockPool:
    def __init__(self, block_tokens: int, total_blocks: int):
        if min(block_tokens, total_blocks) < 1:
            raise ValueError("pool dimensions must be positive")
        self.block_tokens = block_tokens
        self.free = set(range(total_blocks))
        self.requests: dict[str, Request] = {}

    def extend(self, request_id: str, tokens: int) -> Request:
        if tokens < 1:
            raise ValueError("a request extension must add one or more tokens")
        old = self.requests.get(request_id, Request(0, ()))
        length = old.tokens + tokens
        needed = (length + self.block_tokens - 1) // self.block_tokens - len(old.blocks)
        if needed > len(self.free):
            raise ValueError("insufficient free blocks")
        chosen = tuple(sorted(self.free)[:needed])
        self.free.difference_update(chosen)
        current = Request(length, old.blocks + chosen)
        self.requests[request_id] = current
        return current

    def release(self, request_id: str) -> None:
        self.free.update(self.requests.pop(request_id).blocks)

    def lookup(self, request_id: str, position: int) -> tuple[int, int]:
        request = self.requests[request_id]
        if not 0 <= position < request.tokens:
            raise ValueError("position is outside this request")
        block, slot = divmod(position, self.block_tokens)
        return request.blocks[block], slot

    def unused_slots(self) -> int:
        return sum(len(req.blocks) * self.block_tokens - req.tokens for req in self.requests.values())


if __name__ == "__main__":
    pool = BlockPool(block_tokens=4, total_blocks=6)
    pool.extend("A", 3)
    pool.extend("B", 5)
    print("A after two more tokens", pool.extend("A", 2))
    print("A token 4 maps to", pool.lookup("A", 4))
    print("unused live slots", pool.unused_slots())
