import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))

from divergence_model import (
    UINT32_MASK,
    apply_task,
    lane_slot_fraction,
    logical_index,
    restore_results,
    takes_right,
    warp_path_counts,
)


class LayoutTests(unittest.TestCase):
    def test_exact_interleaving_of_two_warps(self):
        expected = [index for pair in zip(range(32), range(32, 64)) for index in pair]
        self.assertEqual([logical_index(i, 64, True) for i in range(64)], expected)

    def test_tails_are_preserved_and_mapping_is_bijective(self):
        for size in (0, 1, 31, 32, 33, 63, 64, 65, 95, 127, 128, 129, 1025):
            for interleaved in (False, True):
                with self.subTest(size=size, interleaved=interleaved):
                    mapping = [logical_index(i, size, interleaved) for i in range(size)]
                    self.assertEqual(sorted(mapping), list(range(size)))
                    tail = size - size % 64
                    self.assertEqual(mapping[tail:], list(range(tail, size)))

    def test_mixed_warps_and_tail_counts(self):
        self.assertEqual(warp_path_counts(65, False), [(32, 0), (0, 32), (1, 0)])
        self.assertEqual(warp_path_counts(65, True), [(16, 16), (16, 16), (1, 0)])
        self.assertEqual(warp_path_counts(33, True), [(32, 0), (0, 1)])

    def test_same_logical_outputs_and_branch_work(self):
        for size in (1, 33, 64, 65, 128, 129, 1025):
            values = [(i * 31 + 11) ^ (i << 3) for i in range(size)]
            for steps in (1, 3, 32):
                with self.subTest(size=size, steps=steps):
                    baseline = [
                        apply_task(value, takes_right(index), steps) for index, value in enumerate(values)
                    ]
                    self.assertEqual(restore_results(values, False, steps), baseline)
                    self.assertEqual(restore_results(values, True, steps), baseline)
            paths = [warp_path_counts(size, order) for order in (False, True)]
            self.assertEqual(sum(right for _, right in paths[0]), sum(right for _, right in paths[1]))


class ModelTests(unittest.TestCase):
    def test_full_warp_same_and_mixed_paths(self):
        self.assertEqual(lane_slot_fraction(32, 0), 1.0)
        self.assertEqual(lane_slot_fraction(0, 32), 1.0)
        self.assertEqual(lane_slot_fraction(16, 16), 0.5)

    def test_tail_and_unequal_costs(self):
        self.assertEqual(lane_slot_fraction(1, 0), 1 / 32)
        self.assertEqual(lane_slot_fraction(31, 1, 1, 4), 35 / 160)
        self.assertEqual(lane_slot_fraction(1, 31, 1, 4), 125 / 160)
        self.assertEqual(lane_slot_fraction(0, 0), 0.0)

    def test_invalid_lane_counts_or_costs(self):
        for args in ((-1, 0), (32, 1), (1, 0, 0, 1)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                lane_slot_fraction(*args)

    def test_unsigned_arithmetic_matches_known_values(self):
        self.assertEqual(apply_task(0, False, 1), 1_013_904_223)
        self.assertEqual(apply_task(0, True, 1), 1)
        self.assertEqual(apply_task(1 << 32, False, 1), 1_013_904_223)
        self.assertEqual(apply_task(UINT32_MASK, True, 1), 511 * 22_695_477 % (1 << 32) + 1)
