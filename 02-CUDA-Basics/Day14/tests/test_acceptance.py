import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

RUNNER_PATH = Path(__file__).resolve().parents[1] / "examples" / "acceptance.py"
SPEC = importlib.util.spec_from_file_location("day14_acceptance", RUNNER_PATH)
RUNNER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNNER)


class AcceptanceRunnerTests(unittest.TestCase):
    def test_cpu_commands_cover_all_lessons(self):
        with patch.object(RUNNER, "run_command") as run:
            RUNNER.run_cpu_checks()
        calls = [call.args[0] for call in run.call_args_list]
        self.assertEqual([Path(command[-2]).parent.name for command in calls], [
            "Day08", "Day09", "Day10", "Day11", "Day12", "Day13",
        ])
        self.assertTrue(all(Path(command[-2]).is_dir() for command in calls))

    def test_gpu_checks_follow_successful_compile(self):
        with tempfile.TemporaryDirectory() as parent:
            build_dir = Path(parent) / "artifacts"
            with patch.object(RUNNER, "run_command") as run:
                RUNNER.run_gpu_checks("nvcc", build_dir)
            calls = [call.args[0] for call in run.call_args_list]
        self.assertEqual(calls[0], ["nvcc", "--version"])
        self.assertEqual(len(calls), 13)
        for compile_command, check_command in zip(calls[1::2], calls[2::2]):
            self.assertTrue(Path(compile_command[-3]).is_file())
            self.assertEqual(check_command, [compile_command[-1], "--check"])

    def test_compile_failure_prevents_running_stale_binary(self):
        with tempfile.TemporaryDirectory() as parent:
            build_dir = Path(parent)
            failure = subprocess.CalledProcessError(1, ["nvcc"])
            with patch.object(RUNNER, "run_command", side_effect=[None, failure]) as run:
                with self.assertRaises(subprocess.CalledProcessError):
                    RUNNER.run_gpu_checks("nvcc", build_dir)
            self.assertEqual(run.call_count, 2)


if __name__ == "__main__":
    unittest.main()
