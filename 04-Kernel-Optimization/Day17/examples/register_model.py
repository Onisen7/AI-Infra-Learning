"""Model per-thread output ownership and register-style accumulation."""


def output_thread_groups(m, n, rows_per_thread):
    if min(m, n, rows_per_thread) < 1:
        raise ValueError("Dimensions and rows_per_thread must be positive")
    rows_per_block = 8 * rows_per_thread
    for row_base in range(0, m, rows_per_block):
        for col_base in range(0, n, 16):
            for ty in range(8):
                for tx in range(16):
                    col = col_base + tx
                    first_row = row_base + ty * rows_per_thread
                    if col < n and first_row < m:
                        yield [
                            (row, col)
                            for row in range(first_row, min(first_row + rows_per_thread, m))
                        ]


def register_gemm(a, b, m, n, k, rows_per_thread):
    if min(m, n, k, rows_per_thread) < 1 or len(a) != m * k or len(b) != k * n:
        raise ValueError("Expected positive dimensions and contiguous row-major inputs")
    output = [0] * (m * n)
    for outputs in output_thread_groups(m, n, rows_per_thread):
        col = outputs[0][1]
        accumulators = [0] * len(outputs)
        for p in range(k):
            b_value = b[p * n + col]
            for i, (row, _) in enumerate(outputs):
                accumulators[i] += a[row * k + p] * b_value
        for (row, col), value in zip(outputs, accumulators):
            output[row * n + col] = value
    return output


if __name__ == "__main__":
    print(register_gemm([1, 2, 3, 4, 5, 6], [7, 8, 9, 10, 11, 12], 2, 2, 3, 2))
