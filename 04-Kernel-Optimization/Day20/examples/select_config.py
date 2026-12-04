"""Rank only complete, verified SGEMM candidate tables."""

import argparse
import csv
import math
from pathlib import Path


CANDIDATES = {"tiled_8", "tiled_16", "register_2", "register_4"}
SHAPES = {(64, 64, 64), (127, 251, 65), (16, 512, 128), (256, 256, 256)}
FIELDS = ("mode", "m", "n", "k", "device_median_ms", "gflops", "max_abs_error")


def rank_candidates(source):
    reader = csv.DictReader(source)
    if tuple(reader.fieldnames or ()) != FIELDS:
        raise ValueError("Unexpected benchmark header")
    results = {shape: {} for shape in SHAPES}
    for line, row in enumerate(reader, start=2):
        try:
            if None in row:
                raise ValueError("too many columns")
            shape = tuple(int(row[key]) for key in ("m", "n", "k"))
            mode = row["mode"]
            if shape not in results or mode not in CANDIDATES:
                raise ValueError("unexpected shape or mode")
            if mode in results[shape]:
                raise ValueError("duplicate candidate")
            latency = float(row["device_median_ms"])
            gflops = float(row["gflops"])
            error = float(row["max_abs_error"])
            if not all(math.isfinite(value) for value in (latency, gflops, error)):
                raise ValueError("measurements must be finite")
            if latency <= 0 or gflops <= 0 or error < 0:
                raise ValueError("invalid measurements")
        except (TypeError, ValueError) as error:
            raise ValueError(f"line {line}: {error}") from error
        results[shape][mode] = latency

    for shape, candidates in results.items():
        if candidates.keys() != CANDIDATES:
            missing = ", ".join(sorted(CANDIDATES - candidates.keys()))
            raise ValueError(f"shape {shape} is missing: {missing}")
    return {
        shape: sorted(candidates.items(), key=lambda item: (item[1], item[0]))
        for shape, candidates in sorted(results.items())
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("benchmark_csv", type=Path)
    args = parser.parse_args()
    try:
        with args.benchmark_csv.open(encoding="utf-8-sig", newline="") as stream:
            rankings = rank_candidates(stream)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print("m,n,k,mode,median_ms,runner_up,runner_up_ms")
    for (m, n, k), candidates in rankings.items():
        (winner, median), (second, runner_up) = candidates[:2]
        print(f"{m},{n},{k},{winner},{median},{second},{runner_up}")


if __name__ == "__main__":
    main()
