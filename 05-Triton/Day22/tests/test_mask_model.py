import importlib.util
from pathlib import Path
import unittest

PATH = Path(__file__).resolve().parents[1] / "examples" / "mask_model.py"
SPEC = importlib.util.spec_from_file_location("day22_mask_model", PATH)
MODEL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODEL)


class ProgramMaskTests(unittest.TestCase):
    def test_final_program_and_mask(self):
        tail = MODEL.plan_programs(10, 8)[1]
        self.assertEqual([offset for offset, valid in tail if valid], [8, 9])
        self.assertEqual(len(tail), 8)

    def test_element_coverage_and_guards(self):
        for block in (8, 16):
            for length in (0, 1, 7, 8, 9, 15, 16, 17):
                data = list(range(length))
                self.assertEqual(MODEL.masked_add(data, block), [x + 3 for x in data] + [None] * 3)

    def test_invalid_block(self):
        for block in (0, 3):
            with self.assertRaises(ValueError):
                MODEL.plan_programs(10, block)


if __name__ == "__main__":
    unittest.main()
