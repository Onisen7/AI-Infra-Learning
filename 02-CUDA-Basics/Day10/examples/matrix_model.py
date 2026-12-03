"""CPU model of a rectangular 2D launch with distinct physical row strides."""


def launch_shape(rows, cols, bx=16, by=8):
    if min(rows, cols) < 0 or min(bx, by) <= 0:
        raise ValueError("invalid logical shape or block size")
    return (cols + bx - 1) // bx, (rows + by - 1) // by


def add_into(a, b, c, rows, cols, lda, ldb, ldc, bx=16, by=8):
    gx, gy = launch_shape(rows, cols, bx, by)
    if min(lda, ldb, ldc) < cols or any(
        len(buffer) < rows * stride for buffer, stride in ((a, lda), (b, ldb), (c, ldc))
    ):
        raise ValueError("invalid leading dimension or buffer length")
    for block_y in range(gy):
        for block_x in range(gx):
            for ty in range(by):
                for tx in range(bx):
                    row = block_y * by + ty
                    col = block_x * bx + tx
                    if row < rows and col < cols:
                        c[row * ldc + col] = a[row * lda + col] + b[row * ldb + col]


if __name__ == "__main__":
    a = [1, 2, 3, -99, 4, 5, 6, -99]
    b = [5, -1, 1, -99, -99, -2, 0, 1, -99, -99]
    output = [None] * 9
    add_into(a, b, output, 2, 3, 4, 5, 4, 2, 2)
    print("CPU 2x3 model with row and end guards:", output)
