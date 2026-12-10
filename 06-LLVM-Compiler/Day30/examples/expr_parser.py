"""Build a tree for names, integers, +, -, *, and parentheses."""

import argparse
from dataclasses import dataclass
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Day29" / "examples"))
from lexer import Token, lex


@dataclass(frozen=True)
class Integer:
    value: int


@dataclass(frozen=True)
class Name:
    value: str


@dataclass(frozen=True)
class Negate:
    operand: "Expression"


@dataclass(frozen=True)
class Binary:
    operator: str
    left: "Expression"
    right: "Expression"


Expression = Integer | Name | Negate | Binary


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.index = 0

    @property
    def current(self) -> Token:
        return self.tokens[self.index]

    def expect(self, kind: str) -> Token:
        token = self.current
        if token.kind != kind:
            raise ValueError(
                f"line {token.line}, column {token.column}: expected {kind}, got {token.kind}"
            )
        self.index += 1
        return token

    def sum(self) -> Expression:
        left = self.product()
        while self.current.kind in ("+", "-"):
            operator = self.expect(self.current.kind).kind
            left = Binary(operator, left, self.product())
        return left

    def product(self) -> Expression:
        left = self.atom()
        while self.current.kind == "*":
            self.expect("*")
            left = Binary("*", left, self.atom())
        return left

    def atom(self) -> Expression:
        token = self.current
        if token.kind == "INTEGER":
            return Integer(int(self.expect("INTEGER").text))
        if token.kind == "NAME":
            return Name(self.expect("NAME").text)
        if token.kind == "-":
            self.expect("-")
            return Negate(self.atom())
        if token.kind == "(":
            self.expect("(")
            inside = self.sum()
            self.expect(")")
            return inside
        raise ValueError(f"line {token.line}, column {token.column}: expected operand, got {token.kind}")


def parse(source: str) -> Expression:
    parser = Parser(lex(source))
    expression = parser.sum()
    parser.expect("EOF")
    return expression


def prefix(node: Expression) -> str:
    if isinstance(node, Binary):
        return f"({node.operator} {prefix(node.left)} {prefix(node.right)})"
    if isinstance(node, Negate):
        return f"(neg {prefix(node.operand)})"
    return str(node.value)


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("expression")
    args = cli.parse_args()
    try:
        print(prefix(parse(args.expression)))
    except ValueError as error:
        cli.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
