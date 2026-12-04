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
REGISTER = load_example("Day17", "register_model")


class RegisterModelTests(unittest.TestCase):
    def test_each_output_has_exactly_one_owner(self):
        for rows in (1, 2, 4):
            outputs = [
                coord for group in REGISTER.output_thread_groups(33, 17, rows) for coord in group
            ]
            self.assertEqual(sorted(outputs), [(r, c) for r in range(33) for c in range(17)])

    def test_register_accumulation_on_tail_shapes(self):
        for m, n, k in ((1, 1, 1), (17, 23, 19), (33, 17, 9)):
            a = [i % 13 - 7 for i in range(m * k)]
            b = [i % 7 - 4 for i in range(k * n)]
            for rows in (1, 2, 4):
                self.assertEqual(
                    REGISTER.register_gemm(a, b, m, n, k, rows),
                    BASELINE.row_major_gemm(a, b, m, n, k),
                )

    def test_invalid_configuration(self):
        with self.assertRaises(ValueError):
            REGISTER.register_gemm([1], [1], 1, 1, 1, 0)


if __name__ == "__main__":
    unittest.main()
