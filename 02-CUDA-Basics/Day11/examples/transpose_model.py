"""CPU model for both naive CUDA transpose mappings."""


def transpose_into(source, output, rows, cols, lda, ldt, bx, by, read_major):
    if min(rows, cols) < 0 or min(bx, by) <= 0 or lda < cols or ldt < rows:
        raise ValueError("invalid matrix geometry")
    if len(source) < rows * lda or len(output) < cols * ldt:
        raise ValueError("buffer too small")
    width, height = (cols, rows) if read_major else (rows, cols)
    for gy in range((height + by - 1) // by):
        for gx in range((width + bx - 1) // bx):
            for ty in range(by):
                for tx in range(bx):
                    x, y = gx * bx + tx, gy * by + ty
                    if x < width and y < height:
                        row, col = (y, x) if read_major else (x, y)
                        output[col * ldt + row] = source[row * lda + col]


if __name__ == "__main__":
    data = [1, 2, 3, 0, 4, 5, 6, 0]
    for read_major in (True, False):
        target = [None] * 10
        transpose_into(data, target, 2, 3, 4, 3, 2, 2, read_major)
        print("CPU model", ("read-major" if read_major else "write-major"), target)
