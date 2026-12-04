"""Trace intermediate buffers and source-level traffic for a pointwise chain."""


def separate(values):
    scaled = [value * 0.5 for value in values]
    biased = [value + 0.25 for value in scaled]
    return [max(0.0, value) for value in biased]


def fused(values):
    return [max(0.0, value * 0.5 + 0.25) for value in values]


def global_bytes(length, element_bytes=4):
    if length < 0 or element_bytes < 1:
        raise ValueError("Invalid traffic parameters")
    return {"separate": 6 * length * element_bytes, "fused": 2 * length * element_bytes}


if __name__ == "__main__":
    print(fused([-2, -0.5, 0, 2]))
    print(global_bytes(4099))
