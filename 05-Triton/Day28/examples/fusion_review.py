"""Combine matched Triton and CUDA fusion benchmark outputs."""

import argparse
import csv
import math
from pathlib import Path
import sys

FIELDS = ("mode", "n", "block", "launches", "modeled_global_bytes", "device_median_ms")
SIZES = (4099, 1048579)


def read_results(stream, modes):
    reader = csv.DictReader(stream)
    if tuple(reader.fieldnames or ()) != FIELDS:
        raise ValueError("Unexpected benchmark header")
    results = {}
    for row in reader:
        try:
            if None in row:
                raise ValueError("extra columns")
            size, label = int(row["n"]), row["mode"]
            latency = float(row["device_median_ms"])
            block, launches = int(row["block"]), int(row["launches"])
            byte_count = int(row["modeled_global_bytes"])
            if label not in modes or size not in SIZES or (size, label) in results:
                raise ValueError("unexpected or repeated benchmark case")
            expected_block, expected_launches = modes[label]
            if (block, launches) != (expected_block, expected_launches) or byte_count != 8 * size * launches:
                raise ValueError("benchmark launch or traffic metadata mismatch")
            if not math.isfinite(latency) or latency <= 0:
                raise ValueError("device time must be positive and finite")
        except (TypeError, ValueError) as error:
            raise ValueError(f"line {reader.line_num}: {error}") from error
        results[size, label] = latency
    if results.keys() != {(size, label) for size in SIZES for label in modes}:
        raise ValueError("Incomplete benchmark")
    return results


def compare(triton_stream, cuda_stream):
    triton = read_results(triton_stream, {"separate": (256, 3), "fused": (256, 1)})
    cuda = read_results(cuda_stream, {"cuda_fused": (128, 1)})
    for size in SIZES:
        separate = triton[size, "separate"]
        fused = triton[size, "fused"]
        native = cuda[size, "cuda_fused"]
        yield size, separate, fused, native, separate / fused, fused / native


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("triton_csv", type=Path)
    parser.add_argument("cuda_csv", type=Path)
    args = parser.parse_args()
    try:
        with args.triton_csv.open(encoding="utf-8-sig", newline="") as triton_stream, \
             args.cuda_csv.open(encoding="utf-8-sig", newline="") as cuda_stream:
            rows = list(compare(triton_stream, cuda_stream))
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    writer = csv.writer(sys.stdout)
    writer.writerow(("n", "triton_separate_ms", "triton_fused_ms", "cuda_fused_ms",
                     "separate_over_fused", "triton_over_cuda"))
    writer.writerows(rows)


if __name__ == "__main__":
    main()
