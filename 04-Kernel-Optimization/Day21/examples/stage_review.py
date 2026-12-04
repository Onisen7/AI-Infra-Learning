"""Compare the Day 15 naive baseline with matched Day 20 winners."""

import argparse
import csv
import importlib.util
import math
from pathlib import Path
import sys


DAY20 = Path(__file__).resolve().parents[2] / "Day20" / "examples" / "select_config.py"
SPEC = importlib.util.spec_from_file_location("phase3_select_config", DAY20)
SELECT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SELECT)

BASELINE_SHAPES = {(127, 251, 65), (256, 256, 256)}


def read_baselines(source):
    reader = csv.DictReader(source)
    if tuple(reader.fieldnames or ()) != SELECT.FIELDS:
        raise ValueError("Unexpected baseline header")
    baselines = {}
    for line, row in enumerate(reader, start=2):
        try:
            if None in row:
                raise ValueError("extra columns")
            if row["mode"] == "cublas_pedantic":
                continue
            if row["mode"] != "naive":
                raise ValueError("unexpected baseline mode")
            shape = tuple(int(row[key]) for key in ("m", "n", "k"))
            if shape not in BASELINE_SHAPES or shape in baselines:
                raise ValueError("unknown or repeated baseline shape")
            latency = float(row["device_median_ms"])
            if not math.isfinite(latency) or latency <= 0:
                raise ValueError("baseline must have a positive finite device time")
        except (TypeError, ValueError) as error:
            raise ValueError(f"baseline line {line}: {error}") from error
        baselines[shape] = latency
    if baselines.keys() != BASELINE_SHAPES:
        raise ValueError("The baseline must cover both default Day 15 shapes")
    return baselines


def compare(baseline_stream, search_stream):
    baseline = read_baselines(baseline_stream)
    rankings = SELECT.rank_candidates(search_stream)
    report = []
    for shape, baseline_ms in sorted(baseline.items()):
        (winner, winner_ms), (next_mode, next_ms) = rankings[shape][:2]
        report.append((*shape, baseline_ms, winner, winner_ms, next_mode, next_ms, baseline_ms / winner_ms))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline_csv", type=Path)
    parser.add_argument("search_csv", type=Path)
    args = parser.parse_args()
    try:
        with args.baseline_csv.open(encoding="utf-8-sig", newline="") as baseline, \
             args.search_csv.open(encoding="utf-8-sig", newline="") as search:
            rows = compare(baseline, search)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    writer = csv.writer(sys.stdout)
    writer.writerow(("m", "n", "k", "naive_ms", "mode", "mode_ms", "runner_up", "runner_up_ms", "speedup"))
    writer.writerows(rows)


if __name__ == "__main__":
    main()
