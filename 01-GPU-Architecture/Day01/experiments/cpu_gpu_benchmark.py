
"""Measure FP32 vector addition with three explicit timing boundaries."""

import argparse
import csv
import math
import platform
import sys
from statistics import median
from time import perf_counter

import torch


DEFAULT_SIZES = (100, 1000, 10_000, 100_000, 1_000_000, 10_000_000)
FIELDS = (
    "size", "cpu_median_ms", "gpu_resident_median_ms", "gpu_end_to_end_median_ms",
    "cpu", "gpu", "platform", "torch_version", "torch_cuda_version",
    "cpu_threads", "warmup", "rounds", "gpu_batch", "verification",
)


def wall_time_ms(operation):
    start = perf_counter()
    result = operation()
    return (perf_counter() - start) * 1000, result


@torch.inference_mode()
def benchmark_size(size, warmup, rounds, gpu_batch, use_cuda):
    # Small integers are exactly representable in FP32. Build the reference in integer arithmetic.
    indices = torch.arange(size, dtype=torch.int32)
    left, right = indices.remainder(17), indices.remainder(11).sub_(5)
    reference = (left + right).to(torch.float32)
    a, b = left.to(torch.float32), right.to(torch.float32)
    del indices, left, right
    cpu_output = torch.empty_like(a)

    def cpu_add():
        return torch.add(a, b, out=cpu_output)

    for _ in range(warmup):
        cpu_add()
    cpu_samples = [wall_time_ms(cpu_add)[0] for _ in range(rounds)]
    torch.testing.assert_close(cpu_output, reference, rtol=0, atol=0)

    row = {
        "size": size,
        "cpu_median_ms": median(cpu_samples),
        "cpu": platform.processor() or platform.machine(),
        "platform": platform.platform(),
        "torch_version": torch.__version__,
        "cpu_threads": torch.get_num_threads(),
        "warmup": warmup,
        "rounds": rounds,
        "verification": "cpu_pass",
    }
    if not use_cuda:
        return row

    device_a, device_b = a.to("cuda"), b.to("cuda")
    device_output = torch.empty_like(device_a)

    def gpu_end_to_end():
        # CPU inputs enter; the call returns a CPU result. .cpu() waits on the copy.
        return torch.add(a.to("cuda"), b.to("cuda")).cpu()

    for _ in range(warmup):
        for _ in range(gpu_batch):
            torch.add(device_a, device_b, out=device_output)
        gpu_end_to_end()
    torch.cuda.synchronize()

    start = torch.cuda.Event(enable_timing=True)
    stop = torch.cuda.Event(enable_timing=True)
    resident_samples = []
    for _ in range(rounds):
        start.record()
        for _ in range(gpu_batch):
            torch.add(device_a, device_b, out=device_output)
        stop.record()
        stop.synchronize()
        resident_samples.append(start.elapsed_time(stop) / gpu_batch)
    torch.testing.assert_close(device_output.cpu(), reference, rtol=0, atol=0)

    end_to_end_samples = []
    for _ in range(rounds):
        torch.cuda.synchronize()
        elapsed_ms, result = wall_time_ms(gpu_end_to_end)
        end_to_end_samples.append(elapsed_ms)
        torch.testing.assert_close(result, reference, rtol=0, atol=0)

    row.update(
        gpu_resident_median_ms=median(resident_samples),
        gpu_end_to_end_median_ms=median(end_to_end_samples),
        gpu=torch.cuda.get_device_name(),
        torch_cuda_version=torch.version.cuda,
        gpu_batch=gpu_batch,
        verification="cpu_and_cuda_pass",
    )
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sizes", type=int, nargs="+", default=DEFAULT_SIZES)
    parser.add_argument("--warmup", type=int, default=5)
    parser.add_argument("--rounds", type=int, default=15)
    parser.add_argument("--gpu-batch", type=int, default=20)
    parser.add_argument("--cpu-threads", type=int, default=1)
    device = parser.add_mutually_exclusive_group()
    device.add_argument("--cpu-only", action="store_true")
    device.add_argument("--require-cuda", action="store_true")
    parser.add_argument("--output", help="Create a new CSV file instead of writing to stdout")
    args = parser.parse_args()
    if min(*args.sizes, args.warmup, args.rounds, args.gpu_batch, args.cpu_threads) < 1:
        parser.error("sizes, warmup, rounds, gpu-batch and cpu-threads must be positive")
    if max(args.sizes) > torch.iinfo(torch.int32).max:
        parser.error("sizes must fit the int32 input generator")

    torch.set_num_threads(args.cpu_threads)
    use_cuda = not args.cpu_only and torch.cuda.is_available()
    if args.require_cuda and not use_cuda:
        parser.error("CUDA is unavailable. Select a GPU runtime and use a CUDA build of PyTorch.")
    if not use_cuda:
        print("CPU-only run. GPU fields will be empty.", file=sys.stderr)

    rows = [
        benchmark_size(size, args.warmup, args.rounds, args.gpu_batch, use_cuda)
        for size in args.sizes
    ]
    for row in rows:
        if any(not math.isfinite(value) for value in row.values() if isinstance(value, float)):
            raise RuntimeError("Benchmark produced a non-finite measurement")

    if args.output:
        with open(args.output, "x", encoding="utf-8", newline="") as result_file:
            writer = csv.DictWriter(result_file, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
    else:
        writer = csv.DictWriter(sys.stdout, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
