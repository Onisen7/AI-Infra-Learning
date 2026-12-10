"""Walk two LLVM control-flow paths, then interpret the phi result."""

import argparse
from pathlib import Path
import sys

PHASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PHASE / "Day31" / "examples"))
sys.path.insert(0, str(PHASE))
from evaluator import signed_i64
from llvm_support import execute_i64


BRANCH_IR = """define i64 @calc(i64 %x) {
entry:
  %lower = icmp slt i64 %x, 0
  br i1 %lower, label %negative, label %other

negative:
  %magnitude = sub i64 0, %x
  %r0 = add i64 %magnitude, 2
  br label %join

other:
  %r1 = add i64 %x, 1
  br label %join

join:
  %result = phi i64 [ %r0, %negative ], [ %r1, %other ]
  ret i64 %result
}
"""


def reference(value: int) -> int:
    value = signed_i64(value)
    return signed_i64(2 - value if value < 0 else value + 1)


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("values", nargs="*", type=int, default=[-3, 0, 5])
    args = cli.parse_args()
    print(BRANCH_IR)
    for value in args.values:
        actual = execute_i64(BRANCH_IR, "calc", (signed_i64(value),))
        expected = reference(value)
        if actual != expected:
            cli.exit(1, f"input {value}: expected {expected}, got {actual}\n")
        print(f"x={value}: result={actual}")


if __name__ == "__main__":
    main()
