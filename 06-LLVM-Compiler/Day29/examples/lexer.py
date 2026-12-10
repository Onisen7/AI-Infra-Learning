"""Scan a small integer expression language and preserve source positions."""

import argparse
from dataclasses import dataclass
import string


WORD_START = string.ascii_letters + "_"
WORD_BODY = WORD_START + string.digits
SYMBOLS = "+-*()"
WHITESPACE = " \t\r\n"


@dataclass(frozen=True)
class Token:
    kind: str
    text: str
    start: int
    end: int
    line: int
    column: int


def lex(source: str) -> list[Token]:
    """Offsets are zero-based and half-open. Lines and columns start at one."""
    tokens = []
    cursor = 0
    line = 1
    column = 1

    while cursor < len(source):
        char = source[cursor]
        if char in WHITESPACE:
            cursor += 1
            if char == "\n":
                line += 1
                column = 1
            else:
                column += 1
            continue

        start = cursor
        cursor += 1
        if char in string.digits:
            kind = "INTEGER"
            while cursor < len(source) and source[cursor] in string.digits:
                cursor += 1
        elif char in WORD_START:
            kind = "NAME"
            while cursor < len(source) and source[cursor] in WORD_BODY:
                cursor += 1
        elif char in SYMBOLS:
            kind = char
        else:
            raise ValueError(f"line {line}, column {column}: unexpected character {char!r}")

        tokens.append(Token(kind, source[start:cursor], start, cursor, line, column))
        column += cursor - start

    tokens.append(Token("EOF", "", cursor, cursor, line, column))
    return tokens


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("expression")
    args = parser.parse_args()
    try:
        for token in lex(args.expression):
            print(f"{token.line}:{token.column} {token.kind:<7} {token.text!r}")
    except ValueError as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
