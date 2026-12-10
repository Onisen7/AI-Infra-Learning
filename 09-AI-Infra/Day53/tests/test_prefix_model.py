from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from prefix_model import PrefixCache


class PrefixTests(unittest.TestCase):
    def test_reads_only_the_shared_prefix(self):
        cache = PrefixCache()
        cache.remember((2,5,8,9))
        self.assertEqual(cache.match((2,5,4)), 2)
        self.assertEqual(cache.match((7,5,8,9)), 0)

    def test_remembering_a_branch_preserves_previous_prefix(self):
        cache = PrefixCache()
        cache.remember((2,5,8,9))
        cache.remember((2,5,4))
        self.assertEqual(cache.match((2,5,4)), 3)
        self.assertEqual(cache.match((2,5,8,9)), 4)
        self.assertEqual(cache.match((2,5,8)), 3)

    def test_empty_cache_and_empty_lookup(self):
        cache = PrefixCache()
        self.assertEqual(cache.match((1,)), 0)
        self.assertEqual(cache.match(()), 0)


if __name__ == "__main__":
    unittest.main()
