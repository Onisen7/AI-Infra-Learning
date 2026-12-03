"""Explore offsets for rectangular views into an independent backing buffer."""


def address(row, col, offset, strides):
    return offset + row * strides[0] + col * strides[1]


def add_views(a, a_view, b, b_view, out, out_view, rows, cols):
    for row in range(rows):
        for col in range(cols):
            a_index = address(row, col, *a_view)
            b_index = address(row, col, *b_view)
            output_index = address(row, col, *out_view)
            out[output_index] = a[a_index] + b[b_index]
    return out


if __name__ == "__main__":
    values_in_column_order = [1, 4, 2, 5, 3, 6]
    print(add_views(values_in_column_order, (0, (1, 2)), [10]*6, (0, (3, 1)),
                    [None]*8, (0, (4, 1)), 2, 3))
