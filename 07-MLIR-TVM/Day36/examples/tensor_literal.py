"""Read a rectangular tensor literal, retaining rows and shape together."""

import argparse
from dataclasses import dataclass
import json


@dataclass(frozen=True)
class TensorLiteral:
    rows: tuple[tuple[int, ...], ...]

    @property
    def shape(self) -> tuple[int, int]:
        return len(self.rows), len(self.rows[0])

    def flat(self) -> tuple[int, ...]:
        return tuple(value for row in self.rows for value in row)


def parse_literal(text: str) -> TensorLiteral:
    raw = json.loads(text)
    if not isinstance(raw, list) or not raw or not all(isinstance(row, list) and row for row in raw):
        raise ValueError("expected a nonempty list of nonempty rows")

    columns = len(raw[0])
    for index, row in enumerate(raw):
        if len(row) != columns:
            raise ValueError(f"row {index}: expected {columns} columns, got {len(row)}")
        if any(type(value) is not int or abs(value) > (1 << 24) for value in row):
            raise ValueError(f"row {index}: expected integers in the exact f32 range [-2^24, 2^24]")
    return TensorLiteral(tuple(tuple(row) for row in raw))


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("literal")
    args = cli.parse_args()
    try:
        tensor = parse_literal(args.literal)
    except ValueError as error:
        cli.exit(1, f"{error}\n")
    print(f"shape: {tensor.shape}")
    print(f"row-major: {tensor.flat()}")


if __name__ == "__main__":
    main()
