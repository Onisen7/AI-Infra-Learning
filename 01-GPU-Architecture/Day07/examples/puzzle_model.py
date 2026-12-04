"""Independent CPU models of the GPU-Puzzles review pipeline."""


def separate(a, b):
    if len(a) != len(b):
        raise ValueError("inputs must have equal lengths")
    mapped = [value + 10 for value in a]
    combined = [left + right for left, right in zip(mapped, b)]
    return [max(value, 0) for value in combined]


def fused(a, b):
    if len(a) != len(b):
        raise ValueError("inputs must have equal lengths")
    return [max((left + 10) + right, 0) for left, right in zip(a, b)]


def block_totals(values, width):
    if width <= 0:
        raise ValueError("width must be positive")
    return [sum(values[start:start + width]) for start in range(0, len(values), width)]


if __name__ == "__main__":
    a, b = [-15, -13, 1, 4, -22], [2, 3, -4, 0, 20]
    values = fused(a, b)
    if values != separate(a, b):
        raise RuntimeError("pipeline mismatch")
    print("CPU output:", values)
    print("CPU block totals:", block_totals(values, 4))
