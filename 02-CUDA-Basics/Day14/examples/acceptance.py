"""Replay Phase 2 correctness checks from a repository checkout."""

import argparse
from pathlib import Path
import shlex
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[3]
CUDA_BASICS = ROOT / "02-CUDA-Basics"
PROGRAMS = {
    8: "vector_add",
    9: "error_pipeline",
    10: "matrix_add",
    11: "transpose",
    12: "two_stage_reduce",
    13: "stream_pipeline",
}


def run_command(arguments: list[str]) -> None:
    print(shlex.join(arguments), flush=True)
    subprocess.run(arguments, cwd=ROOT, check=True)


def run_cpu_checks() -> None:
    for day in PROGRAMS:
        tests = CUDA_BASICS / f"Day{day:02d}" / "tests"
        run_command([sys.executable, "-B", "-m", "unittest", "discover", "-s", str(tests), "-v"])


def run_gpu_checks(compiler: str, build_dir: Path) -> None:
    build_dir.mkdir(parents=True, exist_ok=True)
    suffix = ".exe" if sys.platform == "win32" else ""
    run_command([compiler, "--version"])
    for day, name in PROGRAMS.items():
        lesson = CUDA_BASICS / f"Day{day:02d}"
        source = lesson / "examples" / f"{name}.cu"
        binary = build_dir / f"day{day:02d}_{name}{suffix}"
        run_command([compiler, "-O3", "-std=c++17", "-lineinfo", str(source), "-o", str(binary)])
        run_command([str(binary), "--check"])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gpu", action="store_true", help="Also compile and run CUDA correctness checks")
    parser.add_argument("--build-dir", type=Path, default=ROOT / "build" / "day14")
    args = parser.parse_args()

    compiler = shutil.which("nvcc") if args.gpu else None
    if args.gpu and compiler is None:
        parser.error("--gpu requires nvcc on PATH and an NVIDIA GPU")

    try:
        run_cpu_checks()
        print("CPU checks passed for Day 8–13.", flush=True)
        if compiler:
            run_gpu_checks(compiler, args.build_dir.resolve())
            print("GPU checks passed for Day 8–13.", flush=True)
        else:
            print("GPU checks skipped. Use --gpu on a CUDA-capable host.", flush=True)
    except (OSError, subprocess.CalledProcessError) as error:
        print(f"Acceptance failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
