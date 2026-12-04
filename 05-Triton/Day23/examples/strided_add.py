"""Add two rectangular tensors with separate element strides in Triton."""

import argparse
import csv
from pathlib import Path
import sys

import torch
import triton
import triton.language as tl

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from triton_timing import median_device_ms

GUARD = -1234.0


@triton.jit
def add_2d(x, y, out, m, n, xs0, xs1, ys0, ys1, os0, os1, br: tl.constexpr, bc: tl.constexpr):
    row = tl.program_id(0) * br + tl.arange(0, br)
    col = tl.program_id(1) * bc + tl.arange(0, bc)
    valid = (row[:, None] < m) & (col[None, :] < n)
    a = tl.load(x + row[:, None] * xs0 + col[None, :] * xs1, mask=valid, other=0.0)
    b = tl.load(y + row[:, None] * ys0 + col[None, :] * ys1, mask=valid, other=0.0)
    tl.store(out + row[:, None] * os0 + col[None, :] * os1, a + b, mask=valid)


def make_input(values, layout):
    if layout == "transposed":
        return values.T.contiguous().T
    if layout == "padded":
        m, n = values.shape
        backing = torch.full((m, n + 4), GUARD, dtype=values.dtype, device=values.device)
        view = backing[:, 1:n + 1]
        view.copy_(values)
        return view
    return values


def exercise(m, n, layout, measure, writer):
    original = torch.arange(m * n, device="cuda", dtype=torch.int32).reshape(m, n)
    x = make_input((original % 31 - 13).float(), layout)
    y = ((original % 19) - 7).float()
    storage = torch.full((m + 1, n + 3), GUARD, dtype=x.dtype, device=x.device)
    output = storage[:m, 1:n + 1]
    br, bc = 8, 32
    grid = (triton.cdiv(m, br), triton.cdiv(n, bc))

    def launch():
        add_2d[grid](x, y, output, m, n, *x.stride(), *y.stride(), *output.stride(), br, bc)

    launch()
    torch.testing.assert_close(output, x + y, rtol=0, atol=0)
    for guard in (storage[:m, 0], storage[:m, n + 1:], storage[m, :]):
        if not bool(torch.all(guard == GUARD)):
            raise AssertionError(f"Guard was changed with M={m} N={n}, layout={layout}")
    if measure:
        elapsed = median_device_ms(launch, x.device)
        writer.writerow((layout, m, n, *x.stride(), br, bc, elapsed))
    else:
        print(f"{layout}: pass, M={m} N={n}, x strides={x.stride()}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not torch.cuda.is_available() or not torch.version.cuda:
        parser.error("Use an NVIDIA CUDA environment with PyTorch and Triton")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    if not args.check:
        writer.writerow(("layout", "m", "n", "x_row_stride", "x_col_stride", "block_rows", "block_cols",
                         "device_median_ms"))
    sizes = ((1, 1), (1, 35), (9, 1), (9, 35)) if args.check else ((33, 257), (257, 1025))
    for m, n in sizes:
        for layout in ("contiguous", "transposed", "padded"):
            exercise(m, n, layout, not args.check, writer)


if __name__ == "__main__":
    main()
