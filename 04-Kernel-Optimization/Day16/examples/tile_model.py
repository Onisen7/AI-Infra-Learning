"""Model output tiling, zero-padded loads and tile-level data reuse."""


def tiled_gemm(a: list[int], b: list[int], m: int, n: int, k: int, tile: int) -> list[int]:
    if min(m, n, k, tile) < 1 or len(a) != m * k or len(b) != k * n:
        raise ValueError("Expected positive dimensions and contiguous row-major inputs")
    output = [0] * (m * n)
    for row_base in range(0, m, tile):
        for col_base in range(0, n, tile):
            acc = [[0] * tile for _ in range(tile)]
            for k_base in range(0, k, tile):
                a_tile = [
                    [a[row * k + p] if row < m and p < k else 0
                     for p in range(k_base, k_base + tile)]
                    for row in range(row_base, row_base + tile)
                ]
                b_tile = [
                    [b[p * n + col] if p < k and col < n else 0
                     for col in range(col_base, col_base + tile)]
                    for p in range(k_base, k_base + tile)
                ]
                for y in range(tile):
                    for x in range(tile):
                        acc[y][x] += sum(a_tile[y][p] * b_tile[p][x] for p in range(tile))
            for row in range(row_base, min(row_base + tile, m)):
                for col in range(col_base, min(col_base + tile, n)):
                    output[row * n + col] = acc[row - row_base][col - col_base]
    return output


def tile_requests(tile: int) -> tuple[int, int]:
    """Return naive and cooperative input element requests for a full tile step."""
    if tile < 1:
        raise ValueError("tile must be positive")
    return 2 * tile**3, 2 * tile**2


if __name__ == "__main__":
    print(tiled_gemm([1, 2, 3, 4, 5, 6], [7, 8, 9, 10, 11, 12], 2, 2, 3, 2))
    print(tile_requests(16))
