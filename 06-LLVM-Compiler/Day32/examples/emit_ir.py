"""Turn an integer expression AST into a single-block LLVM IR function."""

import argparse
from pathlib import Path
import sys

PHASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PHASE / "Day31" / "examples"))
sys.path.insert(0, str(PHASE))
from evaluator import Binary, Expression, Integer, Name, Negate, parse, signed_i64

INSTRUCTIONS = {"+": "add", "-": "sub", "*": "mul"}


class FunctionEmitter:
    def __init__(self, parameters: tuple[str, ...]):
        if len(set(parameters)) != len(parameters):
            raise ValueError("parameter names must be unique")
        self.values = {name: f"%arg{index}" for index, name in enumerate(parameters)}
        self.instructions: list[str] = []

    def binary(self, opcode: str, left: str, right: str) -> str:
        result = f"%v{len(self.instructions)}"
        self.instructions.append(f"  {result} = {opcode} i64 {left}, {right}")
        return result

    def emit(self, node: Expression) -> str:
        if isinstance(node, Integer):
            return str(signed_i64(node.value))
        if isinstance(node, Name):
            if node.value not in self.values:
                raise ValueError(f"unknown parameter: {node.value}")
            return self.values[node.value]
        if isinstance(node, Negate):
            return self.binary("sub", "0", self.emit(node.operand))
        if isinstance(node, Binary):
            return self.binary(INSTRUCTIONS[node.operator], self.emit(node.left), self.emit(node.right))
        raise ValueError(f"unsupported expression: {node!r}")


def emit_function(node: Expression, parameters: tuple[str, ...] = ()) -> str:
    emitter = FunctionEmitter(parameters)
    result = emitter.emit(node)
    args = ", ".join(f"i64 {name}" for name in emitter.values.values())
    return "\n".join([f"define i64 @calc({args}) {{", "entry:", *emitter.instructions,
                      f"  ret i64 {result}", "}"]) + "\n"


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--param", action="append", default=[], metavar="NAME")
    cli.add_argument("--verify", action="store_true")
    cli.add_argument("expression")
    args = cli.parse_args()
    try:
        text = emit_function(parse(args.expression), tuple(args.param))
        if args.verify:
            from llvm_support import verified_module
            verified_module(text)
        print(text, end="")
    except (ValueError, ImportError, RuntimeError) as error:
        cli.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
