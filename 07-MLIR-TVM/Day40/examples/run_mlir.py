"""Compile tensor MLIR with IREE and validate the CPU results."""

import argparse
from pathlib import Path
import sys

import numpy as np

PHASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PHASE / "Day38" / "examples"))
from broadcast_lab import TensorLiteral, emit_broadcast, parse_literal, reference


def compile_cpu(source: str):
    from iree import compiler, runtime

    vm_bytes = compiler.compile_str(
        source,
        target_backends=["llvm-cpu"],
        extra_args=["--iree-llvmcpu-target-cpu=host"],
    )
    return runtime.load_vm_flatbuffer(vm_bytes, driver="local-task")


def run_bias_add(matrix: TensorLiteral, bias: tuple[int, ...]) -> np.ndarray:
    expected = np.array(reference(matrix, bias), dtype=np.float32)
    program = compile_cpu(emit_broadcast(*matrix.shape))
    array = np.array(matrix.rows, dtype=np.float32)
    vector = np.array(bias, dtype=np.float32)
    original = array.copy()
    output = program.bias_add(array, vector).to_host()
    np.testing.assert_array_equal(output, expected)
    np.testing.assert_array_equal(array, original)
    return output


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("matrix", nargs="?", default="[[1,2,3],[4,5,6]]")
    cli.add_argument("bias", nargs="?", default="[10,20,30]")
    args = cli.parse_args()
    matrix = parse_literal(args.matrix)
    bias = parse_literal("[" + args.bias + "]").rows[0]
    print(run_bias_add(matrix, bias))


if __name__ == "__main__":
    main()
