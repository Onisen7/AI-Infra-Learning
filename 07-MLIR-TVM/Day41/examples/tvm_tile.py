"""Split a TVM column loop and check the generated native CPU function."""

import argparse
import csv
from statistics import median
import sys
from time import perf_counter_ns

import numpy as np
import tvm
from tvm import te


def schedule(rows: int, columns: int, tile: int):
    if min(rows, columns) < 1 or tile < 0:
        raise ValueError("expected a positive shape and a nonnegative tile")
    matrix = te.placeholder((rows, columns), dtype="float32", name="matrix")
    bias = te.placeholder((columns,), dtype="float32", name="bias")
    result = te.compute((rows, columns), lambda i, j: matrix[i, j] + bias[j], name="bias_add")
    function = te.create_prim_func([matrix, bias, result])
    program = tvm.s_tir.Schedule(tvm.IRModule({"main": function}))
    if tile:
        block = program.get_sblock("bias_add")
        _, column = program.get_loops(block)
        program.split(column, factors=[None, tile])
    return program.mod


def run(rows: int, columns: int, tile: int, measure: bool = False):
    module = schedule(rows, columns, tile)
    executable = tvm.compile(module, target="llvm")
    entry = executable["main"]
    matrix = (np.arange(rows * columns, dtype=np.float32) % 17).reshape(rows, columns) - 4
    bias = np.arange(columns, dtype=np.float32) % 7
    a = tvm.runtime.tensor(matrix)
    b = tvm.runtime.tensor(bias)
    out = tvm.runtime.tensor(np.full((rows, columns), np.nan, dtype=np.float32))
    entry(a, b, out)
    result = out.numpy()
    np.testing.assert_array_equal(result, matrix + bias)
    elapsed = None
    if measure:
        for _ in range(5):
            entry(a, b, out)
        samples = []
        for _ in range(7):
            start = perf_counter_ns()
            for _ in range(30):
                entry(a, b, out)
            samples.append((perf_counter_ns() - start) / 30 / 1e6)
        elapsed = median(samples)
    return module, result, elapsed


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--tile", default=4, type=int)
    cli.add_argument("--benchmark", action="store_true")
    args = cli.parse_args()
    if args.benchmark:
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(("rows", "columns", "tile", "median_wall_ms"))
        for rows, columns in ((32, 31), (128, 129)):
            for tile in (0, 4, 8):
                _, _, elapsed = run(rows, columns, tile, measure=True)
                writer.writerow((rows, columns, tile, elapsed))
    else:
        module, result, _ = run(2, 5, args.tile)
        print(module.script())
        print(result)


if __name__ == "__main__":
    main()
