"""Compare the same Triton affine–ReLU computation with and without fusion."""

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
BLOCK = 256


@triton.jit
def apply_elementwise(x, out, size, operation: tl.constexpr, block: tl.constexpr):
    index = tl.program_id(0) * block + tl.arange(0, block)
    valid = index < size
    value = tl.load(x + index, mask=valid, other=0)
    if operation == "mul":
        result = value * 0.5
    elif operation == "add":
        result = value + 0.25
    elif operation == "relu":
        result = tl.maximum(value, 0.0)
    else:
        result = tl.maximum(value * 0.5 + 0.25, 0.0)
    tl.store(out + index, result, mask=valid)


def exercise(size, measure, writer):
    x = ((torch.arange(size, device="cuda", dtype=torch.int32) % 127) - 63).float() / 16.0
    tmp1, tmp2 = torch.empty_like(x), torch.empty_like(x)
    storage = torch.full((size + BLOCK,), GUARD, device=x.device, dtype=x.dtype)
    out = storage[:size]
    expected = torch.relu(x * 0.5 + 0.25)
    grid = (triton.cdiv(size, BLOCK),)

    def separate():
        apply_elementwise[grid](x, tmp1, size, "mul", BLOCK)
        apply_elementwise[grid](tmp1, tmp2, size, "add", BLOCK)
        apply_elementwise[grid](tmp2, out, size, "relu", BLOCK)

    def fused():
        apply_elementwise[grid](x, out, size, "fused", BLOCK)

    for label, launches, launch in (("separate", 3, separate), ("fused", 1, fused)):
        storage.fill_(GUARD)
        launch()
        torch.testing.assert_close(out, expected, rtol=0, atol=0)
        if not bool(torch.all(storage[size:] == GUARD)):
            raise AssertionError(f"{label} wrote into padding for N={size}")
        if measure:
            elapsed = median_device_ms(launch, x.device)
            writer.writerow((label, size, BLOCK, launches, 2 * size * x.element_size() * launches, elapsed))
        else:
            print(f"{label}: pass for N={size}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not torch.cuda.is_available() or not torch.version.cuda:
        parser.error("Use PyTorch with NVIDIA CUDA and Triton")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    if not args.check:
        writer.writerow(("mode", "n", "block", "launches", "modeled_global_bytes", "device_median_ms"))
    for size in (1, 255, 256, 257, 513) if args.check else (4099, 1048579):
        exercise(size, not args.check, writer)


if __name__ == "__main__":
    main()
