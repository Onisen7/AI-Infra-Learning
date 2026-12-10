"""Compile and compare a small integer language with top-level ifneg."""

import argparse
from dataclasses import dataclass
from pathlib import Path
import sys

PHASE = Path(__file__).resolve().parents[2]
for day in ("Day32", "Day33"):
    sys.path.insert(0, str(PHASE / day / "examples"))
from compare_ir import simplify
from emit_ir import FunctionEmitter, emit_function
from evaluator import evaluate, parse_bindings, signed_i64
from expr_parser import Expression, Parser
from lexer import lex
from llvm_support import execute_i64


@dataclass(frozen=True)
class Conditional:
    condition: Expression
    when_negative: Expression
    otherwise: Expression


def expect_keyword(parser: Parser, word: str) -> None:
    token = parser.current
    if token.kind != "NAME" or token.text != word:
        raise ValueError(f"line {token.line}, column {token.column}: expected {word}")
    parser.expect("NAME")


def parse_program(source: str) -> Expression | Conditional:
    parser = Parser(lex(source))
    if parser.current.text == "ifneg":
        expect_keyword(parser, "ifneg")
        condition = parser.sum()
        expect_keyword(parser, "then")
        negative = parser.sum()
        expect_keyword(parser, "else")
        node = Conditional(condition, negative, parser.sum())
    else:
        node = parser.sum()
    parser.expect("EOF")
    return node


def emit_program(node: Expression | Conditional, names: tuple[str, ...]) -> str:
    if not isinstance(node, Conditional):
        return emit_function(node, names)
    builder = FunctionEmitter(names)
    condition = builder.emit(node.condition)
    builder.instructions.extend([
        f"  %is_negative = icmp slt i64 {condition}, 0",
        "  br i1 %is_negative, label %negative, label %other",
        "negative:",
    ])
    negative = builder.emit(node.when_negative)
    builder.instructions.extend(["  br label %join", "other:"])
    other = builder.emit(node.otherwise)
    builder.instructions.extend([
        "  br label %join",
        "join:",
        f"  %selected = phi i64 [ {negative}, %negative ], [ {other}, %other ]",
        "  ret i64 %selected",
    ])
    arguments = ", ".join(f"i64 {value}" for value in builder.values.values())
    return "\n".join([f"define i64 @calc({arguments}) {{", "entry:", *builder.instructions, "}"]) + "\n"


def run(source: str, bindings: dict[str, int]) -> tuple[str, str, int]:
    node = parse_program(source)
    raw = emit_program(node, tuple(bindings))
    optimized = simplify(raw)
    if isinstance(node, Conditional):
        negative = evaluate(node.condition, bindings) < 0
        expected = evaluate(node.when_negative if negative else node.otherwise, bindings)
    else:
        expected = evaluate(node, bindings)
    arguments = tuple(signed_i64(value) for value in bindings.values())
    for stage, text in (("raw", raw), ("optimized", optimized)):
        actual = execute_i64(text, "calc", arguments)
        if actual != expected:
            raise ValueError(f"{stage} disagrees with interpreter: {actual} != {expected}")
    return raw, optimized, expected


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--bind", action="append", default=[], metavar="NAME=VALUE")
    cli.add_argument("expression")
    args = cli.parse_args()
    try:
        raw, optimized, result = run(args.expression, parse_bindings(args.bind))
    except (ValueError, RuntimeError) as error:
        cli.exit(1, f"{error}\n")
    print("Raw IR:\n" + raw)
    print("After InstCombine:\n" + optimized)
    print(f"Verified result: {result}")


if __name__ == "__main__":
    main()
