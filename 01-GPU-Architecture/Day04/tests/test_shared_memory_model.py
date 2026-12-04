import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))

from shared_memory_model import bank_load_ways, stencil_reference, tiled_stencil


class StencilTests(unittest.TestCase):
    def test_internal_halos_and_partial_block(self):
        self.assertEqual(tiled_stencil([1, 2, 3, 4, 5], 3), [3, 6, 9, 12, 9])

    def test_single_thread_owns_both_halos(self):
        self.assertEqual(tiled_stencil([-4, 2, 7], 1), [-2, 5, 9])

    def test_empty_and_single_element(self):
        self.assertEqual(tiled_stencil([], 128), [])
        self.assertEqual(tiled_stencil([-7], 128), [-7])

    def test_rejects_invalid_block_size(self):
        for block in (0, -1):
            with self.subTest(block=block), self.assertRaises(ValueError):
                tiled_stencil([1], block)

    def test_matches_independent_oracle_around_block_boundaries(self):
        rng = random.Random(4)
        for block in (1, 2, 3, 31, 32, 33, 128):
            sizes = {block - 1, block, block + 1, 2 * block, 2 * block + 1}
            for size in sorted(sizes):
                values = [rng.randrange(-20, 21) for _ in range(size)]
                with self.subTest(block=block, size=size):
                    self.assertEqual(tiled_stencil(values, block), stencil_reference(values))


class BankTests(unittest.TestCase):
    def test_contiguous_row_and_padded_column(self):
        self.assertEqual(bank_load_ways(range(3, 35)), 1)
        self.assertEqual(bank_load_ways(row * 33 + 3 for row in range(32)), 1)

    def test_unpadded_column_and_stride_two(self):
        self.assertEqual(bank_load_ways(row * 32 + 3 for row in range(32)), 32)
        self.assertEqual(bank_load_ways(2 * lane for lane in range(32)), 2)

    def test_broadcast_partial_and_no_active_lanes(self):
        self.assertEqual(bank_load_ways([6] * 32), 1)
        self.assertEqual(bank_load_ways([0, 0, 32]), 2)
        self.assertEqual(bank_load_ways([]), 0)
