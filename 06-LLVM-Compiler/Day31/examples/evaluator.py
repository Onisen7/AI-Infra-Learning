"""Evaluate the course AST using signed 64-bit wrapping arithmetic."""

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Day30" / "examples"))
from expr_parser import Binary, Expression, Integer, Name, Negate, parse

BITS = 64
MODULUS = 1 << BITS
SIGN = 1 << (BITS - 1)


def signed_i64(value: int) -> int:
    """Interpret the low 64 bits as a signed integer."""
    low_bits = value % MODULUS
    return low_bits - MODULUS if low_bits >= SIGN else low_bits


def evaluate(node: Expression, bindings: dict[str, int]) -> int:
    if isinstance(node, Integer):
        return signed_i64(node.value)
    if isinstance(node, Name):
        if node.value not in bindings:
            raise ValueError(f"unbound name: {node.value}")
        return signed_i64(bindings[node.value])
    if isinstance(node, Negate):
        return signed_i64(-evaluate(node.operand, bindings))
    if isinstance(node, Binary):
        left = evaluate(node.left, bindings)
        right = evaluate(node.right, bindings)
        if node.operator == "+":
            return signed_i64(left + right)
        if node.operator == "-":
            return signed_i64(left - right)
        if node.operator == "*":
            return signed_i64(left * right)
    raise ValueError(f"unsupported expression: {node!r}")


def parse_bindings(pairs: list[str]) -> dict[str, int]:
    bindings = {}
    for pair in pairs:
        key, separator, number = pair.partition("=")
        if not separator or not key.isascii() or not key.isidentifier() or key in bindings:
            raise ValueError(f"expected a unique ASCII name=value binding: {pair!r}")
        bindings[key] = int(number, 10)
    return bindings


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--bind", action="append", default=[], metavar="NAME=VALUE")
    cli.add_argument("expression")
    args = cli.parse_args()
    try:
        print(evaluate(parse(args.expression), parse_bindings(args.bind)))
    except ValueError as error:
        cli.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
