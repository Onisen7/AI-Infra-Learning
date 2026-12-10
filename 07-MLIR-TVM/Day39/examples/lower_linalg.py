"""Run real MLIR conversion passes and keep intermediate forms visible."""

import argparse
from pathlib import Path
import subprocess
import sys

PHASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PHASE / "Day38" / "examples"))
from broadcast_lab import emit_broadcast

ELEMENTWISE = "func.func(convert-elementwise-to-linalg)"
BUFFERIZE = "one-shot-bufferize{bufferize-function-boundaries}"
LOOPS = "func.func(convert-linalg-to-loops)"
PIPELINES = {
    "linalg": (ELEMENTWISE,),
    "buffers": (ELEMENTWISE, BUFFERIZE),
    "loops": (ELEMENTWISE, BUFFERIZE, LOOPS),
}


def lower(text: str, stage: str) -> str:
    from iree.compiler.tools.binaries import find_tool

    pipeline = "builtin.module(" + ",".join(PIPELINES[stage]) + ")"
    result = subprocess.run(
        [find_tool("iree-opt"), f"--pass-pipeline={pipeline}"],
        input=text, text=True, encoding="utf-8", capture_output=True, check=False,
    )
    if result.returncode:
        raise ValueError(result.stderr.strip() or "iree-opt failed")
    return result.stdout


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--stage", choices=("source", *PIPELINES), default="loops")
    cli.add_argument("--rows", type=int, default=2)
    cli.add_argument("--columns", type=int, default=3)
    args = cli.parse_args()
    try:
        source = emit_broadcast(args.rows, args.columns)
        print(source if args.stage == "source" else lower(source, args.stage), end="")
    except (ImportError, OSError, ValueError) as error:
        cli.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
