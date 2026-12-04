"""Triton constant add with mask, tail checks, and CUDA event timing."""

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
def constant_add(x_ptr, out_ptr, n_elements, block: tl.constexpr):
    offsets = tl.program_id(axis=0) * block + tl.arange(0, block)
    valid = offsets < n_elements
    values = tl.load(x_ptr + offsets, mask=valid, other=0.0)
    tl.store(out_ptr + offsets, values + 3.0, mask=valid)


def exercise(size, measure, writer):
    x = ((torch.arange(size, device="cuda", dtype=torch.int32) % 61) - 30).to(torch.float32)
    expected = x + 3.0
    storage = torch.full((size + 1024,), GUARD, dtype=x.dtype, device=x.device)
    out = storage[:size]

    def run(label, block, launch):
        storage.fill_(GUARD)
        launch()
        torch.testing.assert_close(out, expected, rtol=0, atol=0)
        if not bool(torch.all(storage[size:] == GUARD)):
            raise AssertionError(f"{label}: modified guard at size {size}")
        if measure:
            elapsed = median_device_ms(launch, x.device)
            logical_gbs = 2 * size * x.element_size() / (elapsed * 1e6)
            writer.writerow((label, size, block or "", elapsed, logical_gbs))
        else:
            print(f"{label}: pass at N={size}, block={block}")

    run("torch", None, lambda: torch.add(x, 3.0, out=out))
    for block in (256, 1024):
        run("triton", block, lambda: constant_add[(triton.cdiv(size, block),)](x, out, size, block))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not torch.cuda.is_available() or not torch.version.cuda:
        parser.error("Use a Linux environment with NVIDIA CUDA, PyTorch and Triton")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    if not args.check:
        writer.writerow(("mode", "n", "block", "device_median_ms", "logical_gb_s"))
    sizes = (1, 255, 256, 257, 1023, 1024, 1025) if args.check else (4099, 1048579)
    for size in sizes:
        exercise(size, not args.check, writer)


if __name__ == "__main__":
    main()
