
"""Compare a Python loop and NumPy on the same array values."""

import argparse
from statistics import median
from time import perf_counter

import numpy as np


def python_add(a, b, out):
    for index in range(len(a)):
        out[index] = a[index] + b[index]


def measure_ms(operation, warmup, rounds):
    for _ in range(warmup):
        operation()
    samples = []
    for _ in range(rounds):
        start = perf_counter()
        operation()
        samples.append((perf_counter() - start) * 1000)
    return median(samples)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--size", type=int, default=100_000)
    parser.add_argument("--warmup", type=int, default=3)
    parser.add_argument("--rounds", type=int, default=9)
    args = parser.parse_args()
    if min(args.size, args.warmup, args.rounds) < 1:
        parser.error("size, warmup and rounds must be positive")

    # Both paths use the same values. Data conversion and allocation are outside the timer.
    a = np.arange(args.size, dtype=np.float64) % 17
    b = np.arange(args.size, dtype=np.float64) % 11 - 5
    a_list, b_list = a.tolist(), b.tolist()
    python_output = [0.0] * args.size
    numpy_output = np.empty_like(a)
    python_ms = measure_ms(
        lambda: python_add(a_list, b_list, python_output), args.warmup, args.rounds
    )
    numpy_ms = measure_ms(
        lambda: np.add(a, b, out=numpy_output), args.warmup, args.rounds
    )
    np.testing.assert_array_equal(python_output, a + b)
    np.testing.assert_array_equal(numpy_output, a + b)
    print(f"N={args.size}, Python={python_ms:.6f} ms, NumPy={numpy_ms:.6f} ms")
    print("Correctness: PASS")


if __name__ == "__main__":
    main()
