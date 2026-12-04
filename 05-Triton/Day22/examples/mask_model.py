"""Model the offsets and guards of a one-dimensional Triton grid."""


def plan_programs(length: int, block: int) -> list[list[tuple[int, bool]]]:
    if length < 0 or block < 1 or block & (block - 1):
        raise ValueError("length must be nonnegative and block must be a power of two")
    return [
        [(base + lane, base + lane < length) for lane in range(block)]
        for base in range(0, length, block)
    ]


def masked_add(values: list[int], block: int, guard_slots: int = 3) -> list[int | None]:
    if guard_slots < 0:
        raise ValueError("guard_slots must be nonnegative")
    outputs = [None] * (len(values) + guard_slots)
    for program in plan_programs(len(values), block):
        for index, valid in program:
            if valid:
                outputs[index] = values[index] + 3
    return outputs


if __name__ == "__main__":
    print(plan_programs(10, 8)[1])
    print(masked_add([-3, 0, 7], 4))
