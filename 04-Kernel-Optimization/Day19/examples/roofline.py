"""Compute a Roofline estimate with an explicit traffic boundary."""

import argparse
import math


def gemm_work(m: int, n: int, k: int) -> int:
    if min(m, n, k) < 1:
        raise ValueError("M, N and K must be positive")
    return 2 * m * n * k


def ideal_matrix_bytes(m: int, n: int, k: int) -> int:
    """FP32 bytes if each A/B element crosses the boundary once, and C is written once."""
    gemm_work(m, n, k)
    return 4 * (m * k + k * n + m * n)


def roofline(work, traffic_bytes, peak_gflops, bandwidth_gbs, measured_ms=None):
    quantities = [work, traffic_bytes, peak_gflops, bandwidth_gbs]
    if measured_ms is not None:
        quantities.append(measured_ms)
    if any(not math.isfinite(value) or value <= 0 for value in quantities):
        raise ValueError("Work, traffic, rates, and optional time must be positive and finite")
    intensity = work / traffic_bytes
    memory_bound = bandwidth_gbs * intensity
    peak_bound = min(peak_gflops, memory_bound)
    result = {
        "flops_per_byte": intensity,
        "ridge_flops_per_byte": peak_gflops / bandwidth_gbs,
        "memory_ceiling_gflops": memory_bound,
        "roof_gflops": peak_bound,
        "limiting_ceiling": "memory" if memory_bound < peak_gflops else "compute",
    }
    if measured_ms is not None:
        result["achieved_gflops"] = work / (measured_ms * 1e6)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--m", type=int, required=True)
    parser.add_argument("--n", type=int, required=True)
    parser.add_argument("--k", type=int, required=True)
    parser.add_argument("--peak-gflops", type=float, required=True)
    parser.add_argument("--bandwidth-gbs", type=float, required=True)
    parser.add_argument("--traffic-bytes", type=int)
    parser.add_argument("--level", choices=("dram", "l2"))
    parser.add_argument("--measured-ms", type=float)
    args = parser.parse_args()
    if (args.traffic_bytes is None) != (args.level is None):
        parser.error("--traffic-bytes and --level must be supplied together")
    try:
        work = gemm_work(args.m, args.n, args.k)
        traffic = args.traffic_bytes
        if traffic is None:
            traffic = ideal_matrix_bytes(args.m, args.n, args.k)
        result = roofline(work, traffic, args.peak_gflops, args.bandwidth_gbs, args.measured_ms)
    except ValueError as error:
        parser.error(str(error))

    print(f"traffic_boundary={args.level or 'ideal_one_pass_model'}")
    print(f"work_flops={work}")
    print(f"traffic_bytes={traffic}")
    for key, value in result.items():
        print(f"{key}={value}")


if __name__ == "__main__":
    main()
