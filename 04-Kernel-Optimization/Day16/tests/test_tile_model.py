import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]


def load_example(day, name):
    path = ROOT / day / "examples" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    model = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(model)
    return model


BASELINE = load_example("Day15", "sgemm_model")
TILED = load_example("Day16", "tile_model")


class TileModelTests(unittest.TestCase):
    def test_m_n_k_tails_match_baseline(self):
        for m, n, k in ((1, 1, 1), (3, 5, 31), (17, 23, 19), (16, 16, 16)):
            a = [i % 13 - 7 for i in range(m * k)]
            b = [i % 7 - 4 for i in range(k * n)]
            expected = BASELINE.row_major_gemm(a, b, m, n, k)
            for tile in (4, 8, 16):
                self.assertEqual(TILED.tiled_gemm(a, b, m, n, k, tile), expected)

    def test_full_tile_request_counts(self):
        self.assertEqual(TILED.tile_requests(8), (1024, 128))
        self.assertEqual(TILED.tile_requests(16), (8192, 512))

    def test_invalid_tile(self):
        with self.assertRaises(ValueError):
            TILED.tiled_gemm([1], [1], 1, 1, 1, 0)


if __name__ == "__main__":
    unittest.main()
