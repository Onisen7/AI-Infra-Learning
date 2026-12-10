from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from block_pool import BlockPool


class BlockTests(unittest.TestCase):
    def test_interleaving_can_produce_noncontiguous_physical_blocks(self):
        pool = BlockPool(4, 6)
        pool.extend("A", 3)
        pool.extend("B", 5)
        self.assertEqual(pool.extend("A", 2).blocks, (0, 3))
        self.assertEqual(pool.lookup("A", 4), (3, 0))
        self.assertEqual(pool.unused_slots(), 6)

    def test_failure_does_not_partially_allocate(self):
        pool = BlockPool(4, 2)
        prior = pool.extend("A", 3)
        with self.assertRaisesRegex(ValueError, "insufficient"):
            pool.extend("A", 9)
        self.assertEqual(pool.requests["A"], prior)
        self.assertEqual(pool.free, {1})

    def test_release_returns_whole_blocks(self):
        pool = BlockPool(4, 2)
        pool.extend("A", 5)
        pool.release("A")
        self.assertEqual(pool.extend("B", 5).blocks, (0, 1))
        with self.assertRaises(ValueError):
            pool.lookup("B", 5)


if __name__ == "__main__":
    unittest.main()
