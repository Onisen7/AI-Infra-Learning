import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))

from memory_model import STRIDES, input_index, sector_usage


class SectorTests(unittest.TestCase):
    def test_aligned_strides(self):
        counts = [sector_usage(4 * lane * stride for lane in range(32))[0] for stride in STRIDES]
        self.assertEqual(counts, [4, 8, 16, 32, 32, 32])

    def test_misaligned_contiguous_access(self):
        self.assertEqual(sector_usage(range(4, 132, 4)), (5, 160, 0.8))

    def test_partial_warp_crosses_boundary(self):
        self.assertEqual(sector_usage([28, 32, 36]), (2, 64, 12 / 64))

    def test_lane_order_does_not_change_sectors(self):
        addresses = list(range(0, 128, 4))
        self.assertEqual(sector_usage(addresses), sector_usage(reversed(addresses)))

    def test_broadcast_and_empty_warp(self):
        self.assertEqual(sector_usage([0] * 32), (1, 32, 4 / 32))
        self.assertEqual(sector_usage([]), (0, 0, 0.0))


class IndexTests(unittest.TestCase):
    def test_mapping_matches_independent_cpu_transpose(self):
        for stride in STRIDES:
            tile_size = 32 * stride
            for size in (1, 31, 32, 33, tile_size - 1, tile_size, tile_size + 1, 1025, 4099):
                with self.subTest(stride=stride, size=size):
                    source = list(range(size))
                    result = [source[input_index(i, size, stride)] for i in range(size)]
                    reference = []
                    for start in range(0, size, tile_size):
                        tile = source[start:start + tile_size]
                        if len(tile) != tile_size:
                            reference.extend(tile)
                            continue
                        rows = [tile[row:row + stride] for row in range(0, tile_size, stride)]
                        reference.extend(value for column in zip(*rows) for value in column)
                    self.assertEqual(result, reference)
                    self.assertEqual(sorted(result), source)
