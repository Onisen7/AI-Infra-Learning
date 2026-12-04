"""Model lane masks and verify logical results after reordering CPU tasks."""

import argparse
from collections.abc import Sequence

WARP_SIZE = 32
PAIR_SIZE = 2 * WARP_SIZE
UINT32_MASK = (1 << 32) - 1


def logical_index(physical: int, size: int, interleaved: bool) -> int:
    """Map a physical slot to a logical task, preserving incomplete pairs."""
    if not interleaved or physical >= size - size % PAIR_SIZE:
        return physical
    base, offset = divmod(physical, PAIR_SIZE)
    lane, side = divmod(offset, 2)
    return base * PAIR_SIZE + lane + side * WARP_SIZE


def takes_right(index: int) -> bool:
    return index % PAIR_SIZE >= WARP_SIZE


def warp_path_counts(size: int, interleaved: bool) -> list[tuple[int, int]]:
    counts = []
    for base in range(0, size, WARP_SIZE):
        end = min(base + WARP_SIZE, size)
        right = sum(takes_right(logical_index(index, size, interleaved)) for index in range(base, end))
        counts.append((end - base - right, right))
    return counts


def lane_slot_fraction(left: int, right: int, left_cost: int = 1, right_cost: int = 1) -> float:
    """Estimate useful lane slots for an idealized warp executing separate paths."""
    if min(left, right) < 0 or left + right > WARP_SIZE or min(left_cost, right_cost) <= 0:
        raise ValueError("invalid lane counts or path costs")
    path_slots = WARP_SIZE * ((left > 0) * left_cost + (right > 0) * right_cost)
    return (left * left_cost + right * right_cost) / path_slots if path_slots else 0.0


def apply_task(value: int, right: bool, steps: int) -> int:
    value &= UINT32_MASK
    for _ in range(steps):
        if right:
            value = ((value ^ (value << 9)) * 22_695_477 + 1) & UINT32_MASK
        else:
            value = ((value ^ (value >> 7)) * 1_664_525 + 1_013_904_223) & UINT32_MASK
    return value


def restore_results(values: Sequence[int], interleaved: bool, steps: int) -> list[int]:
    result = [0] * len(values)
    for physical in range(len(values)):
        index = logical_index(physical, len(values), interleaved)
        result[index] = apply_task(values[index], takes_right(index), steps)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--size", type=int, default=65)
    args = parser.parse_args()
    if not 1 <= args.size <= 4096:
        parser.error("--size must be in [1, 4096]")

    print("Theoretical path-slot model, not a GPU timing or hardware metric")
    values = list(range(args.size))
    baseline = [apply_task(value, takes_right(index), 3) for index, value in enumerate(values)]
    for name, interleaved in (("grouped", False), ("interleaved", True)):
        counts = warp_path_counts(args.size, interleaved)
        mixed = sum(left > 0 and right > 0 for left, right in counts)
        print(f"{name}: warps={len(counts)} mixed={mixed} first counts={counts[:4]}")
        if restore_results(values, interleaved, 3) != baseline:
            raise RuntimeError(f"Logical output differs for {name}")
    print("CPU logical outputs match after restoring indices.")


if __name__ == "__main__":
    main()
