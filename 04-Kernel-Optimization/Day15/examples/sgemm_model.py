"""Reference row-major matrix multiplication and output-grid mapping."""

import math


def row_major_gemm(a: list[float], b: list[float], m: int, n: int, k: int) -> list[float]:
    if min(m, n, k) < 1 or len(a) != m * k or len(b) != k * n:
        raise ValueError("Expected positive dimensions and contiguous row-major inputs")
    return [
        math.fsum(a[row * k + inner] * b[inner * n + col] for inner in range(k))
        for row in range(m)
        for col in range(n)
    ]


def output_coordinates(m: int, n: int, block_x: int = 16, block_y: int = 16) -> set[tuple[int, int]]:
    result = set()
    for by in range((m + block_y - 1) // block_y):
        for bx in range((n + block_x - 1) // block_x):
            for ty in range(block_y):
                for tx in range(block_x):
                    row, col = by * block_y + ty, bx * block_x + tx
                    if row < m and col < n:
                        result.add((row, col))
    return result


if __name__ == "__main__":
    print(row_major_gemm([1, 2, 3, 4, 5, 6], [7, 8, 9, 10, 11, 12], 2, 2, 3))
