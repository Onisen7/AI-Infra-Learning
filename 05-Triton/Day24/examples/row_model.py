"""Teach masked row reduction and mean broadcasting on the CPU."""

import math


def center_row(values, block):
    width = len(values)
    if not 1 <= width <= block:
        raise ValueError("One block must cover a nonempty row")
    lanes = list(values) + [0] * (block - width)
    row_mean = math.fsum(lanes) / width
    return row_mean, [lanes[i] - row_mean for i in range(width)]


if __name__ == "__main__":
    print(center_row([1, 4, 7], 4))
