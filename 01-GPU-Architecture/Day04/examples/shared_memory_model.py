"""Model a block exchange and scalar FP32 shared-memory bank accesses on CPU."""

import argparse
from collections.abc import Iterable, Sequence

BANKS = 32


def stencil_reference(values: Sequence[int]) -> list[int]:
    padded = [0, *values, 0]
    return [sum(padded[index:index + 3]) for index in range(len(values))]


def tiled_stencil(values: Sequence[int], block_size: int) -> list[int]:
    if block_size <= 0:
        raise ValueError("block_size must be positive")
    output = []
    for base in range(0, len(values), block_size):
        active = min(block_size, len(values) - base)
        tile = [0] * (block_size + 2)

        # Phase 1: stand in for all block threads writing their slots.
        for thread in range(block_size):
            index = base + thread
            tile[thread + 1] = values[index] if index < len(values) else 0
        if base > 0:
            tile[0] = values[base - 1]
        after_tile = base + block_size
        if after_tile < len(values):
            tile[-1] = values[after_tile]

        # Phase boundary models the barrier's ordering, not GPU execution.
        for thread in range(active):
            output.append(tile[thread] + tile[thread + 1] + tile[thread + 2])
    return output


def bank_load_ways(word_indices: Iterable[int]) -> int:
    """Return the highest distinct-word count per bank for one scalar load."""
    words_per_bank: list[set[int]] = [set() for _ in range(BANKS)]
    for word in word_indices:
        words_per_bank[word % BANKS].add(word)
    return max(map(len, words_per_bank))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--block-size", type=int, default=3)
    args = parser.parse_args()
    if args.block_size <= 0:
        parser.error("--block-size must be positive")

    values = [1, 2, 3, 4, 5]
    result = tiled_stencil(values, args.block_size)
    if result != stencil_reference(values):
        raise RuntimeError("Stencil mismatch")
    print(f"CPU stencil: input={values} block={args.block_size} output={result}")
    print("Theoretical scalar FP32 bank model (no GPU measurements):")
    for label, step in (("row", 1), ("column pitch=32", 32), ("column pitch=33", 33)):
        ways = bank_load_ways(lane * step for lane in range(BANKS))
        print(f"{label}: {ways} distinct word(s) per busiest bank")
    print(f"same-word load: {bank_load_ways([0] * BANKS)} (broadcast)")


if __name__ == "__main__":
    main()
