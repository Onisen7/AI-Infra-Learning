"""Teaching model of an FP32 block reduction with zero-padded tails."""

import math
import struct


def f32(value):
    return struct.unpack("<f", struct.pack("<f", value))[0]


def sequential_sum(values):
    result = 0.0
    for value in values:
        result = f32(result + f32(value))
    return result


def block_partials(values, block_size=128):
    if block_size < 2 or block_size & (block_size - 1):
        raise ValueError("block size must be a power of two and at least two")
    partials = []
    for first in range(0, len(values), block_size):
        tile = [f32(value) for value in values[first:first + block_size]]
        tile.extend([0.0] * (block_size - len(tile)))
        stride = block_size // 2
        while stride:
            for thread in range(stride):
                tile[thread] = f32(tile[thread] + tile[thread + stride])
            stride //= 2
        partials.append(tile[0])
    return partials


if __name__ == "__main__":
    example = [100_000_000.0, 1.0, -100_000_000.0]
    print("CPU FP32 model: sequential =", sequential_sum(example))
    print("CPU FP32 model: block tree =", sum(block_partials(example, 4)))
    print("Reference math.fsum =", math.fsum(example))
