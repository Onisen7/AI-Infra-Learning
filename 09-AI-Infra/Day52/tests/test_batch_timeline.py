from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from batch_timeline import Job, timeline


class TimelineTests(unittest.TestCase):
    def test_short_job_can_join_vacated_slot(self):
        jobs = [Job("A",0,4),Job("B",0,1),Job("C",1,2)]
        self.assertEqual(timeline(jobs,2,continuous=False), {"A":(0,4),"B":(0,1),"C":(4,6)})
        self.assertEqual(timeline(jobs,2,continuous=True), {"A":(0,4),"B":(0,1),"C":(1,3)})

    def test_idle_interval_and_single_slot(self):
        jobs = [Job("A",2,2),Job("B",8,1)]
        self.assertEqual(timeline(jobs,1,continuous=True), {"A":(2,4),"B":(8,9)})

    def test_rejects_invalid_and_duplicate_jobs(self):
        with self.assertRaises(ValueError):
            timeline([Job("A",0,0)], 1, continuous=True)
        with self.assertRaises(ValueError):
            timeline([Job("A",0,2), Job("A",2,3)], 1, continuous=True)


if __name__ == "__main__":
    unittest.main()
