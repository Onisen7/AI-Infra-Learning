"""Center each row using masked reduction and scalar broadcasting."""

import argparse
import csv
from pathlib import Path
import sys

import torch
import triton
import triton.language as tl

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from triton_timing import median_device_ms

GUARD = -4321.0


@triton.jit
def center_rows(x, out, width, x_stride, out_stride, block: tl.constexpr):
    row = tl.program_id(0)
    col = tl.arange(0, block)
    valid = col < width
    values = tl.load(x + row * x_stride + col, mask=valid, other=0.0)
    mean = tl.sum(values, axis=0) / width
    tl.store(out + row * out_stride + col, values - mean, mask=valid)


def exercise(rows, width, measure, writer):
    arange = torch.arange(rows * width, device="cuda", dtype=torch.int32).reshape(rows, width)
    x = ((arange % 61) - 30).float() / 16.0
    expected = x - x.double().mean(dim=1, keepdim=True).float()
    means = torch.empty((rows, 1), device=x.device, dtype=x.dtype)
    storage = torch.full((rows + 1, width + 3), GUARD, device=x.device, dtype=x.dtype)
    out = storage[:rows, :width]
    block = triton.next_power_of_2(width)

    def torch_launch():
        torch.mean(x, dim=1, keepdim=True, out=means)
        torch.sub(x, means, out=out)

    def triton_launch():
        center_rows[(rows,)](x, out, width, x.stride(0), out.stride(0), block)

    for name, launch in (("torch", torch_launch), ("triton", triton_launch)):
        storage.fill_(GUARD)
        launch()
        torch.testing.assert_close(out, expected, rtol=1e-6, atol=2e-6)
        if not bool(torch.all(storage[:rows, width:] == GUARD) & torch.all(storage[rows] == GUARD)):
            raise AssertionError(f"{name}: a guard slot changed")
        if measure:
            elapsed = median_device_ms(launch, x.device)
            writer.writerow((name, rows, width, block if name == "triton" else "", elapsed))
        else:
            print(f"{name}: pass, rows={rows}, width={width}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not torch.cuda.is_available() or not torch.version.cuda:
        parser.error("Use PyTorch with NVIDIA CUDA and Triton")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    if not args.check:
        writer.writerow(("mode", "rows", "width", "triton_block", "device_median_ms"))
    shapes = ((1, 1), (3, 7), (2, 35), (7, 129), (2, 513)) if args.check else ((1024, 65), (1024, 513))
    for rows, width in shapes:
        exercise(rows, width, not args.check, writer)


if __name__ == "__main__":
    main()
