"""Calculate idealized warp sectors and demonstrate the CPU index mapping."""

import argparse

WARP_SIZE = 32
SECTOR_BYTES = 32
FLOAT_BYTES = 4
STRIDES = (1, 2, 4, 8, 16, 32)


def sector_usage(byte_addresses, element_bytes=FLOAT_BYTES):
    # Count unique bytes to handle duplicate addresses and accesses spanning sectors.
    used_bytes = {
        address + offset
        for address in byte_addresses
        for offset in range(element_bytes)
    }
    sectors = {address // SECTOR_BYTES for address in used_bytes}
    transferred_bytes = len(sectors) * SECTOR_BYTES
    efficiency = len(used_bytes) / transferred_bytes if sectors else 0.0
    return len(sectors), transferred_bytes, efficiency


def input_index(output_index, size, stride):
    tile_size = WARP_SIZE * stride
    complete_size = size - size % tile_size

    # Copy an incomplete final tile without reordering it.
    if output_index >= complete_size:
        return output_index
    tile_base = output_index - output_index % tile_size
    within_tile = output_index - tile_base
    lane = within_tile % WARP_SIZE
    column = within_tile // WARP_SIZE
    return tile_base + lane * stride + column


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stride", choices=STRIDES, type=int)
    parser.add_argument("--offset", default=0, type=int, help="Offset in FP32 elements")
    parser.add_argument("--lanes", default=WARP_SIZE, type=int, help="Active lanes numbered from 0")
    args = parser.parse_args()
    if args.offset < 0 or not 0 <= args.lanes <= WARP_SIZE:
        parser.error("offset must be nonnegative and lanes between 0 and 32")

    print("Theoretical 32-byte sector model (not hardware measurements)")
    for stride in (args.stride,) if args.stride is not None else STRIDES:
        addresses = [(args.offset + lane * stride) * FLOAT_BYTES for lane in range(args.lanes)]
        sectors, transferred, fraction = sector_usage(addresses)
        print(
            f"stride={stride:2d} sectors={sectors:2d} "
            f"sector_bytes={transferred:4d} useful_fraction={fraction:.2%}"
        )


if __name__ == "__main__":
    main()
