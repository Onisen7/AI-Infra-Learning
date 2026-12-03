"""Measure a Triton autotune choice separately from steady-state launches."""

import argparse
import csv
from pathlib import Path
import sys
from time import perf_counter

import torch
import triton
import triton.language as tl

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from triton_timing import median_device_ms

CONFIGURATIONS = ((128, 4), (256, 4), (512, 4), (512, 8))
GUARD = -1234.0


@triton.jit
def add_body(x, y, out, size, block: tl.constexpr):
    index = tl.program_id(0) * block + tl.arange(0, block)
    keep = index < size
    a = tl.load(x + index, mask=keep, other=0)
    b = tl.load(y + index, mask=keep, other=0)
    tl.store(out + index, a + b, mask=keep)


@triton.jit
def fixed_add(x, y, out, size, block: tl.constexpr):
    add_body(x, y, out, size, block)


@triton.autotune(
    configs=[triton.Config({"block": block}, num_warps=warps) for block, warps in CONFIGURATIONS],
    key=["size"],
)
@triton.jit
def tuned_add(x, y, out, size, block: tl.constexpr):
    add_body(x, y, out, size, block)


def exercise(size, measure, writer):
    index = torch.arange(size, device="cuda", dtype=torch.int32)
    x = ((index % 31) - 11).float()
    y = ((index % 29) - 7).float()
    storage = torch.full((size + 512,), GUARD, device=x.device, dtype=x.dtype)
    out = storage[:size]
    expected = x + y

    def validate():
        torch.testing.assert_close(out, expected, rtol=0, atol=0)
        if not bool(torch.all(storage[size:] == GUARD)):
            raise AssertionError(f"An output guard changed for N={size}")

    def automatic():
        tuned_add[lambda meta: (triton.cdiv(size, meta["block"]),)](x, y, out, size)

    torch.cuda.synchronize()
    start = perf_counter()
    automatic()
    torch.cuda.synchronize()
    first_call_ms = (perf_counter() - start) * 1000
    validate()
    choice = tuned_add.best_config
    if measure:
        writer.writerow(("autotune", size, choice.kwargs["block"], choice.num_warps,
                         first_call_ms, median_device_ms(automatic, x.device)))
    else:
        print(f"autotune: pass for N={size}, block={choice.kwargs['block']}, warps={choice.num_warps}")

    for block, warps in CONFIGURATIONS:
        storage.fill_(GUARD)

        def fixed():
            fixed_add[(triton.cdiv(size, block),)](x, y, out, size, block, num_warps=warps)

        fixed()
        validate()
        if measure:
            writer.writerow(("fixed", size, block, warps, "", median_device_ms(fixed, x.device)))
        else:
            print(f"fixed: pass for N={size}, block={block}, warps={warps}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not torch.cuda.is_available() or not torch.version.cuda:
        parser.error("Use PyTorch with NVIDIA CUDA and Triton")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    if not args.check:
        writer.writerow(("mode", "n", "block", "num_warps", "first_call_wall_ms", "device_median_ms"))
    for size in (1, 257, 513) if args.check else (4099, 1048579):
        exercise(size, not args.check, writer)


if __name__ == "__main__":
    main()
