from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from loopback_demo import server_address
from service_batch import Sample, evaluate, measure_request, p95, summarize


class BatchTests(unittest.TestCase):
    def test_p95_by_nearest_rank(self):
        self.assertEqual(p95(list(range(1,21))), 19)
        self.assertIsNone(p95([]))

    def test_http_protocol_on_cpu_loopback(self):
        with server_address() as base:
            samples, wall = evaluate(4,2,lambda: measure_request(base,"fixture","test"))
        self.assertTrue(all(sample.first_ms <= sample.total_ms for sample in samples))
        summary = summarize(samples, wall)
        self.assertEqual(summary["ok"], 4)
        self.assertAlmostEqual(summary["output_tokens_per_second"], 8/wall)

    def test_failed_request_keeps_sample_and_limits_are_enforced(self):
        def fail():
            raise ValueError("fixture error")
        samples, wall = evaluate(1,1,fail)
        self.assertEqual(samples, [Sample(0, "error", error="ValueError")])
        self.assertIsNone(summarize(samples, wall)["first_p95_ms"])
        with self.assertRaises(ValueError):
            evaluate(51,1,fail)


if __name__ == "__main__":
    unittest.main()
