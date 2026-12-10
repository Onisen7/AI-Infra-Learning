"""Compile a typed row-bias graph with optional ReLU."""

import argparse
from pathlib import Path
import sys

import numpy as np

PHASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PHASE / "Day40" / "examples"))
from run_mlir import TensorLiteral, compile_cpu, emit_broadcast, parse_literal
from mlir_support import verify_mlir


def compile_graph(shape: tuple[int, int], bias_length: int, activation: str) -> str:
    if shape[1] != bias_length:
        raise ValueError(f"bias length {bias_length} must match {shape[1]} columns")
    if activation not in ("identity", "relu"):
        raise ValueError(f"unsupported activation: {activation}")
    text = emit_broadcast(*shape, relu=activation == "relu")
    verify_mlir(text)
    return text


def run_graph(matrix: TensorLiteral, bias: tuple[int, ...], activation: str):
    text = compile_graph(matrix.shape, len(bias), activation)
    program = compile_cpu(text)
    a = np.array(matrix.rows, dtype=np.float32)
    b = np.array(bias, dtype=np.float32)
    expected = np.add(a, b)
    if activation == "relu":
        expected = np.maximum(expected, np.float32(0))
    actual = program.bias_add(a, b).to_host()
    np.testing.assert_array_equal(actual, expected)
    return text, actual


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--activation", choices=("identity", "relu"), default="relu")
    cli.add_argument("matrix", nargs="?", default="[[-3,1,2],[5,0,-7]]")
    cli.add_argument("bias", nargs="?", default="[1,-2,3]")
    args = cli.parse_args()
    try:
        text, result = run_graph(
            parse_literal(args.matrix), parse_literal("[" + args.bias + "]").rows[0], args.activation
        )
    except (ImportError, ValueError) as error:
        cli.exit(1, f"{error}\n")
    print(text, end="")
    print(result)


if __name__ == "__main__":
    main()
