"""Count idealized address sectors and model vector bodies plus scalar tails."""


def sector_ids(lanes, stride, offset, sector_bytes=32):
    """Assume the base pointer is aligned to sector_bytes and FP32 is four bytes."""
    if lanes < 0 or stride < 1 or offset < 0 or sector_bytes < 4 or sector_bytes % 4:
        raise ValueError("Invalid lane or sector configuration")
    return {(offset + lane * stride) * 4 // sector_bytes for lane in range(lanes)}


def groups(length):
    if length < 0:
        raise ValueError("length must be nonnegative")
    return [tuple(range(start, min(start + 4, length))) for start in range(0, length, 4)]


def transform(values, stride=1, offset=0):
    if stride < 1 or offset < 0:
        raise ValueError("Invalid stride or offset")
    output = [None] * (offset + (len(values) - 1) * stride + 1 if values else offset)
    for group in groups(len(values)):
        for index in group:
            output[offset + index * stride] = values[index] + 1
    return output


if __name__ == "__main__":
    print([len(sector_ids(32, stride, offset)) for stride, offset in ((1, 0), (1, 1), (4, 0))])
    print(groups(7))
