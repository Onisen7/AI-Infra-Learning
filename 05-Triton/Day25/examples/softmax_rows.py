"""Stable row-wise softmax with explicit FP32 accumulation."""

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
def softmax_kernel(x, out, width, x_stride, out_stride, block: tl.constexpr):
    row = tl.program_id(0)
    col = tl.arange(0, block)
    valid = col < width
    values = tl.load(x + row * x_stride + col, mask=valid, other=-float("inf")).to(tl.float32)
    numerator = tl.exp(values - tl.max(values, axis=0))
    denominator = tl.sum(numerator, axis=0)
    tl.store(out + row * out_stride + col, numerator / denominator, mask=valid)


def exercise(rows, width, dtype, measure, writer):
    values = torch.arange(rows * width, device="cuda", dtype=torch.int32).reshape(rows, width)
    values = ((values % 113) - 56).float() / 8.0
    values[0] += 1000.0
    if rows > 1:
        values[1] -= 1000.0
    x = values.to(dtype)
    expected = torch.softmax(x.to(torch.float64), dim=-1).to(dtype)
    storage = torch.full((rows + 1, width + 3), GUARD, device=x.device, dtype=dtype)
    out = storage[:rows, :width]
    block = triton.next_power_of_2(width)

    def launch():
        softmax_kernel[(rows,)](x, out, width, x.stride(0), out.stride(0), block)

    launch()
    relative, absolute = (2e-5, 1e-7) if dtype == torch.float32 else (2e-3, 2e-5)
    torch.testing.assert_close(out, expected, rtol=relative, atol=absolute)
    torch.testing.assert_close(out.float().sum(dim=1), torch.ones(rows, device=x.device),
                               rtol=0, atol=1e-3 if dtype == torch.float16 else 5e-6)
    if not bool(torch.all(storage[:rows, width:] == GUARD) & torch.all(storage[rows] == GUARD)):
        raise AssertionError("Softmax wrote outside valid output")
    dtype_name = str(dtype).removeprefix("torch.")
    if measure:
        elapsed = median_device_ms(launch, x.device)
        writer.writerow((rows, width, dtype_name, block, elapsed))
    else:
        print(f"pass: rows={rows}, width={width}, dtype={dtype_name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not torch.cuda.is_available() or not torch.version.cuda:
        parser.error("Use PyTorch with NVIDIA CUDA and Triton")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    if not args.check:
        writer.writerow(("rows", "width", "dtype", "block", "device_median_ms"))
    shapes = ((1, 1), (2, 7), (3, 257), (2, 1025), (2, 2049)) if args.check else ((256, 513), (256, 2049))
    for rows, width in shapes:
        for dtype in (torch.float32, torch.float16):
            exercise(rows, width, dtype, not args.check, writer)


if __name__ == "__main__":
    main()
