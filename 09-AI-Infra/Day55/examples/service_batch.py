"""Run a small, bounded loopback benchmark and summarize request-level metrics."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from dataclasses import asdict, dataclass
import json
from math import ceil
from pathlib import Path
from statistics import median
import sys
from time import perf_counter

PHASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PHASE / "Day54" / "examples"))
from stream_metrics import measure_request


@dataclass(frozen=True)
class Sample:
    index: int
    status: str
    prompt_tokens: int | None = None
    output_tokens: int | None = None
    first_ms: float | None = None
    total_ms: float | None = None
    error: str = ""


def evaluate(count: int, parallel: int, send):
    if not 1 <= count <= 50 or not 1 <= parallel <= min(8, count):
        raise ValueError("choose 1–50 requests and 1–8 workers, at most one worker per request")

    def one(index):
        try:
            result = send()
            return Sample(index, "ok", result.prompt_tokens, result.output_tokens,
                          result.first_ms, result.total_ms)
        except (ValueError, OSError) as error:
            return Sample(index, "error", error=type(error).__name__)

    start = perf_counter()
    with ThreadPoolExecutor(max_workers=parallel) as executor:
        samples = list(executor.map(one, range(count)))
    return samples, perf_counter() - start


def p95(values):
    if not values:
        return None
    ordered = sorted(values)
    return ordered[ceil(0.95 * len(ordered)) - 1]


def summarize(samples: list[Sample], wall_seconds: float):
    if wall_seconds <= 0:
        raise ValueError("wall time must be positive")
    good = [sample for sample in samples if sample.status == "ok"]
    first = [sample.first_ms for sample in good]
    totals = [sample.total_ms for sample in good]
    return {
        "ok": len(good),
        "errors": len(samples) - len(good),
        "first_p50_ms": median(first) if first else None,
        "first_p95_ms": p95(first),
        "end_p95_ms": p95(totals),
        "output_tokens_per_second": sum(sample.output_tokens for sample in good) / wall_seconds,
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--base", default="http://127.0.0.1:8000")
    cli.add_argument("--model", required=True)
    cli.add_argument("--prompt", default="Explain paging in one short sentence.")
    cli.add_argument("--requests", type=int, default=8)
    cli.add_argument("--workers", type=int, default=2)
    cli.add_argument("--csv", type=Path, required=True)
    args = cli.parse_args()

    def send():
        return measure_request(args.base, args.model, args.prompt)

    try:
        samples, wall = evaluate(args.requests, args.workers, send)
        with args.csv.open("x", newline="", encoding="utf-8") as handle:
            output = csv.DictWriter(handle, fieldnames=list(asdict(samples[0])))
            output.writeheader()
            output.writerows(asdict(sample) for sample in samples)
        print(json.dumps({"model": args.model, "workers": args.workers, "wall_seconds": wall,
                          **summarize(samples, wall)}))
    except (ValueError, OSError) as error:
        cli.exit(1, f"{error}\n")
    return 0 if all(sample.status == "ok" for sample in samples) else 1


if __name__ == "__main__":
    raise SystemExit(main())
