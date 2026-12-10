"""Emit arith and func operations for two matching rank-2 tensors."""

import argparse
from pathlib import Path
import sys

PHASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PHASE / "Day36" / "examples"))
sys.path.insert(0, str(PHASE))
from tensor_literal import TensorLiteral, parse_literal


def tensor_type(shape: tuple[int, int]) -> str:
    rows, columns = shape
    return f"tensor<{rows}x{columns}xf32>"


def dense(literal: TensorLiteral) -> str:
    rows = ["[" + ", ".join(f"{value}.0" for value in row) + "]" for row in literal.rows]
    return "dense<[" + ", ".join(rows) + "]>"


def emit_add(left: TensorLiteral, right: TensorLiteral) -> str:
    if left.shape != right.shape:
        raise ValueError(f"matching shapes required: {left.shape} vs {right.shape}")
    kind = tensor_type(left.shape)
    return f"""module {{
  func.func @add() -> {kind} {{
    %a = arith.constant {dense(left)} : {kind}
    %b = arith.constant {dense(right)} : {kind}
    %sum = arith.addf %a, %b : {kind}
    return %sum : {kind}
  }}
}}
"""


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--verify", action="store_true")
    cli.add_argument("left")
    cli.add_argument("right")
    args = cli.parse_args()
    try:
        text = emit_add(parse_literal(args.left), parse_literal(args.right))
        if args.verify:
            from mlir_support import verify_mlir
            verify_mlir(text)
        print(text, end="")
    except (ImportError, ValueError) as error:
        cli.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
