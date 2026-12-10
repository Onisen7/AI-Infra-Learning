"""Check row-bias shapes and emit an explicit MLIR linalg.broadcast."""

import argparse
from pathlib import Path
import struct
import sys

PHASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PHASE / "Day37" / "examples"))
sys.path.insert(0, str(PHASE))
from tensor_add_ir import TensorLiteral, parse_literal, tensor_type


def float32(value: int) -> float:
    return struct.unpack("f", struct.pack("f", value))[0]


def reference(matrix: TensorLiteral, bias: tuple[int, ...]) -> tuple[tuple[float, ...], ...]:
    if matrix.shape[1] != len(bias):
        raise ValueError(f"bias width {len(bias)} must equal matrix width {matrix.shape[1]}")
    return tuple(tuple(float32(a + b) for a, b in zip(row, bias)) for row in matrix.rows)


def emit_broadcast(rows: int, columns: int, *, relu: bool = False) -> str:
    if min(rows, columns) < 1:
        raise ValueError("rows and columns must be positive")
    tensor = tensor_type((rows, columns))
    vector = f"tensor<{columns}xf32>"
    tail = f"    return %sum : {tensor}"
    if relu:
        tail = (f"    %zero = arith.constant dense<0.0> : {tensor}\n"
                f"    %out = arith.maximumf %sum, %zero : {tensor}\n"
                f"    return %out : {tensor}")
    return f"""module {{
  func.func @bias_add(%a: {tensor}, %bias: {vector}) -> {tensor} {{
    %init = tensor.empty() : {tensor}
    %wide = linalg.broadcast ins(%bias : {vector}) outs(%init : {tensor}) dimensions = [0]
    %sum = arith.addf %a, %wide : {tensor}
{tail}
  }}
}}
"""


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--verify", action="store_true")
    cli.add_argument("matrix")
    cli.add_argument("bias")
    args = cli.parse_args()
    try:
        matrix = parse_literal(args.matrix)
        bias = parse_literal("[" + args.bias + "]").rows[0]
        result = reference(matrix, bias)
        text = emit_broadcast(*matrix.shape)
        if args.verify:
            from mlir_support import verify_mlir
            verify_mlir(text)
        print(text, end="")
        print(f"Reference: {result}")
    except (ImportError, ValueError) as error:
        cli.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
