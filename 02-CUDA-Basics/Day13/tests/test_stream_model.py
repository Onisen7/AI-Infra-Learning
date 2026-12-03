import importlib.util
from pathlib import Path
import unittest

MODEL_PATH = Path(__file__).resolve().parents[1] / "examples" / "stream_model.py"
SPEC = importlib.util.spec_from_file_location("day13_stream_model", MODEL_PATH)
MODEL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODEL)


class StreamModelTests(unittest.TestCase):
    def test_round_robin_reuses_first_slot_for_tail(self):
        self.assertEqual(MODEL.plan_chunks(513, 256, 2), [(0, 256, 0), (256, 256, 1), (512, 1, 0)])

    def test_empty_and_exact_multiple(self):
        self.assertEqual(MODEL.plan_chunks(0, 8, 2), [])
        self.assertEqual(MODEL.plan_chunks(16, 8, 2), [(0, 8, 0), (8, 8, 1)])

    def test_chunk_model_matches_elementwise_reference(self):
        values = [i % 97 - 43 for i in range(513)]
        for count in (0, 1, 256, 257, 512, 513):
            for streams in (1, 2, 4):
                self.assertEqual(
                    MODEL.run_chunk_model(values[:count], 256, streams),
                    [2 * value + 1 for value in values[:count]],
                )

    def test_invalid_configuration(self):
        for arguments in ((-1, 8, 2), (8, 0, 2), (8, 8, 0)):
            with self.assertRaises(ValueError):
                MODEL.plan_chunks(*arguments)


if __name__ == "__main__":
    unittest.main()
