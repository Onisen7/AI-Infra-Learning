"""Compare validated LLVM output with the independent tree interpreter."""

import argparse
from pathlib import Path
import sys

PHASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PHASE / "Day32" / "examples"))
sys.path.insert(0, str(PHASE))
from emit_ir import emit_function, parse
from evaluator import evaluate, parse_bindings, signed_i64
from llvm_support import execute_i64, native_target, verified_module
from llvmlite import binding as llvm


def simplify(text: str) -> str:
    module = verified_module(text)
    target = native_target()
    module.triple = llvm.get_default_triple()
    module.data_layout = str(target.target_data)
    with llvm.PipelineTuningOptions(speed_level=2) as tuning:
        with llvm.create_pass_builder(target, tuning) as builder:
            with llvm.create_new_module_pass_manager() as passes:
                passes.add_instruction_combine_pass()
                passes.run(module, builder)
    module.verify()
    return str(module)


def compare(expression: str, bindings: dict[str, int]) -> tuple[str, str, int]:
    tree = parse(expression)
    baseline = emit_function(tree, tuple(bindings))
    optimized = simplify(baseline)
    arguments = tuple(signed_i64(value) for value in bindings.values())
    expected = evaluate(tree, bindings)
    for label, module in (("before", baseline), ("after", optimized)):
        result = execute_i64(module, "calc", arguments)
        if result != expected:
            raise ValueError(f"{label}: expected {expected}, got {result}")
    return baseline, optimized, expected


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--bind", action="append", default=[], metavar="NAME=VALUE")
    cli.add_argument("expression")
    args = cli.parse_args()
    try:
        baseline, optimized, value = compare(args.expression, parse_bindings(args.bind))
    except (ValueError, RuntimeError) as error:
        cli.exit(1, f"{error}\n")
    print("Before:\n" + baseline)
    print("After:\n" + optimized)
    print(f"Interpreter, baseline, optimized: {value}")


if __name__ == "__main__":
    main()
