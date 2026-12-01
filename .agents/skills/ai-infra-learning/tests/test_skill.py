"""Exercise course selection, progress guards, and structural validation."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

from check_links import check_links
from get_next_day import course_status
from progress_model import load_progress, render_progress
from validate_lesson import validate_lesson


class RepositoryFixture(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.write("ROADMAP.md", "# 56 天学习路线\n\n计划。")
        self.write("AGENTS.md", "# Rules")
        self.write("README.md", "[学习进度](PROGRESS.md)")
        self.ledger({})

    def write(self, filename, body):
        file = self.root / filename
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(body + "\n", encoding="utf-8")
        return file

    def lesson(self, day, stage="01-Test"):
        path = f"{stage}/Day{day:02d}/README.md"
        self.write(path, f"# Day {day} · Test")
        return path

    def ledger(self, courses):
        data = {"version": 1, "courses": courses}
        self.write("progress.json", json.dumps(data, ensure_ascii=False, indent=2))
        (self.root / "PROGRESS.md").write_text(render_progress(data), encoding="utf-8")

    def command(self, name, *args):
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / name), "--root", str(self.root), *args],
            text=True, encoding="utf-8", errors="replace", capture_output=True, env={
                **os.environ, "PYTHONIOENCODING": "utf-8",
            },
        )

    def snapshot(self):
        return {path.relative_to(self.root): path.read_bytes()
                for path in self.root.rglob("*") if path.is_file()}


class SelectionTests(RepositoryFixture):
    def test_default_finds_first_missing_and_read_only(self):
        first, second = self.lesson(1), self.lesson(2)
        self.ledger({
            "1": {"course": "Generated", "learning": "Completed", "lesson": first,
                  "learning_evidence": "学习者确认"},
            "2": {"course": "Generated", "learning": "In Progress", "lesson": second},
        })
        before = self.snapshot()
        result = self.command("get_next_day.py")
        self.assertEqual(result.returncode, 0, result.stderr)
        selected = json.loads(result.stdout)
        self.assertEqual((selected["outcome"], selected["day"]), ("generate", 3))
        self.assertEqual(selected["previous_learning"], "In Progress")
        self.assertEqual((selected["generated"], selected["completed"]), (2, 1))
        self.assertEqual(self.snapshot(), before)

    def test_existing_day_is_returned_without_overwrite(self):
        lesson = self.lesson(2)
        result = course_status(self.root, requested=2)
        self.assertEqual((result["outcome"], result["lesson"]), ("exists", lesson))
        self.assertTrue(result["warnings"])
        self.assertEqual(course_status(self.root)["day"], 1)

    def test_open_pr_reservations_are_excluded(self):
        self.lesson(1)
        self.assertEqual(course_status(self.root, requested=2, reserved=[2])["outcome"], "reserved")
        self.assertEqual(course_status(self.root, reserved=[2, 3])["day"], 4)
        self.assertEqual(course_status(self.root, reserved=range(2, 57))["outcome"], "waiting")

    def test_missing_record_rejects_a_mismatched_index(self):
        self.ledger({"1": {
            "course": "Generated", "learning": "Pending", "lesson": "01-Test/Day01/README.md",
        }})
        with self.assertRaisesRegex(ValueError, "missing or different course"):
            course_status(self.root)

    def test_partial_directory_is_preserved(self):
        self.write("01-Test/Day01/experiment_report.md", "# Existing notes")
        self.assertEqual(course_status(self.root, requested=1)["outcome"], "reconcile")
        self.assertEqual(course_status(self.root)["day"], 2)

    def test_duplicate_course_directories_are_rejected(self):
        self.lesson(1)
        self.lesson(1, "02-Other")
        with self.assertRaisesRegex(ValueError, "Duplicate course"):
            course_status(self.root)

    def test_invalid_progress_and_duplicate_keys_are_rejected(self):
        self.write("progress.json", '{"version":1,"courses":{"57":{}}}')
        with self.assertRaisesRegex(ValueError, "between 1 and 56"):
            course_status(self.root)
        self.write("progress.json", '{"version":1,"courses":{"1":{},"1":{}}}')
        with self.assertRaisesRegex(ValueError, "Duplicate JSON key"):
            course_status(self.root)

    def test_course_horizon_stops_at_56(self):
        for day in range(1, 57):
            self.lesson(day)
        result = course_status(self.root)
        self.assertEqual(result["outcome"], "complete")
        self.assertIsNone(result["day"])
        self.assertEqual(result["generated"], 56)
        with self.assertRaisesRegex(ValueError, "between 1 and 56"):
            course_status(self.root, requested=57)


class ProgressTests(RepositoryFixture):
    def test_register_preview_and_generation_keep_learning_pending(self):
        self.lesson(1)
        before = self.snapshot()
        preview = self.command("update_progress.py", "register", "1")
        self.assertEqual(preview.returncode, 0, preview.stderr)
        self.assertIn("Generated", preview.stdout)
        self.assertEqual(self.snapshot(), before)
        result = self.command("update_progress.py", "register", "1", "--apply")
        self.assertEqual(result.returncode, 0, result.stderr)
        record = load_progress(self.root)["courses"]["1"]
        self.assertEqual((record["course"], record["learning"]), ("Generated", "Pending"))
        self.assertFalse(record.get("experiments"))
        result = self.command("update_progress.py", "check")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_completion_requires_confirmation_and_preserves_gpu_pending(self):
        lesson = self.lesson(1)
        self.ledger({"1": {
            "course": "Generated", "learning": "In Progress", "lesson": lesson,
            "experiments": {"gpu-kernel": {
                "scope": "gpu", "status": "Experiment Pending", "summary": "No GPU measurement",
            }},
        }})
        before = self.snapshot()
        denied = self.command("update_progress.py", "complete", "1", "--apply")
        self.assertNotEqual(denied.returncode, 0)
        self.assertEqual(self.snapshot(), before)
        result = self.command("update_progress.py", "complete", "1", "--confirm-user", "--apply")
        self.assertEqual(result.returncode, 0, result.stderr)
        record = load_progress(self.root)["courses"]["1"]
        self.assertEqual(record["learning"], "Completed")
        self.assertEqual(record["experiments"]["gpu-kernel"]["status"], "Experiment Pending")

    def test_gpu_verification_needs_evidence_and_has_no_default_measurements(self):
        lesson = self.lesson(1)
        self.ledger({"1": {"course": "Generated", "learning": "Pending", "lesson": lesson}})
        args = ("experiment", "1", "gpu-kernel", "--scope", "gpu", "--summary", "Pending")
        before = self.snapshot()
        result = self.command("update_progress.py", *args, "--verified", "--apply")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.snapshot(), before)
        result = self.command("update_progress.py", *args, "--apply")
        self.assertEqual(result.returncode, 0, result.stderr)
        record = load_progress(self.root)["courses"]["1"]["experiments"]["gpu-kernel"]
        self.assertEqual(record, {"scope": "gpu", "status": "Experiment Pending", "summary": "Pending"})

    def test_verified_cpu_evidence_cannot_be_repurposed_as_gpu(self):
        lesson = self.lesson(1)
        self.write("01-Test/Day01/cpu.md", "CPU result")
        self.ledger({"1": {"course": "Generated", "learning": "Pending", "lesson": lesson}})
        args = (
            "experiment", "1", "kernel", "--scope", "cpu", "--summary", "CPU check passed",
            "--report", "01-Test/Day01/cpu.md", "--verified", "--apply",
        )
        result = self.command("update_progress.py", *args)
        self.assertEqual(result.returncode, 0, result.stderr)
        before = self.snapshot()
        changed_scope = self.command("update_progress.py", *(arg if arg != "cpu" else "gpu" for arg in args))
        self.assertIn("separate experiment IDs", changed_scope.stderr)
        self.assertEqual(self.snapshot(), before)

    @unittest.skipUnless(shutil.which("git"), "git unavailable")
    def test_archive_checks_fetched_main_and_lesson(self):
        def git(*args):
            return subprocess.run(("git", "-C", str(self.root), *args),
                                  text=True, capture_output=True, check=True).stdout.strip()

        git("init", "-q")
        git("add", "AGENTS.md")
        git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-qm", "baseline")
        first_commit = git("rev-parse", "HEAD")
        lesson = self.lesson(1)
        self.ledger({"1": {"course": "Reviewed", "learning": "Pending", "lesson": lesson,
                           "review_evidence": "Fixture review"}})
        git("add", lesson)
        git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-qm", "lesson")
        commit = git("rev-parse", "HEAD")
        git("update-ref", "refs/remotes/origin/main", first_commit)
        args = ("archive", "1", "--pr", "https://github.com/Onisen7/AI-Infra-Learning/pull/1")
        self.assertNotEqual(self.command("update_progress.py", *args, "--merge-commit", commit).returncode, 0)
        git("update-ref", "refs/remotes/origin/main", commit)
        self.assertNotEqual(self.command("update_progress.py", *args, "--merge-commit", first_commit).returncode, 0)
        result = self.command("update_progress.py", *args, "--merge-commit", commit, "--apply")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(load_progress(self.root)["courses"]["1"]["course"], "Archived")

    def test_stale_markdown_is_detected_then_rendered_from_json(self):
        self.write("PROGRESS.md", "Old Markdown")
        self.assertNotEqual(self.command("update_progress.py", "check").returncode, 0)
        result = self.command("update_progress.py", "render", "--apply")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.command("update_progress.py", "check").returncode, 0)


class ContentTests(RepositoryFixture):
    def test_relative_links_and_anchors(self):
        self.write("Reference file.md", "# Heading with space\n\n## 重复\n\n## 重复")
        self.write("doc.md", "\n".join((
            "[Good](<Reference file.md#heading-with-space>)",
            "[中文](<Reference file.md#重复-1>)",
            "[Broken](missing.md)",
            "[Bad anchor](<Reference file.md#bad-anchor>)",
            "[ref]: <Reference file.md#heading-with-space>",
            "~~~markdown",
            "[Ignored example](missing-syntax.md)",
            "~~~",
        )))
        errors = check_links(self.root)
        self.assertEqual(len(errors), 2)
        self.assertTrue(any("missing.md" in error for error in errors))
        self.assertTrue(any("bad-anchor" in error for error in errors))

    def test_missing_course_link_is_reported(self):
        lesson = self.lesson(1)
        self.ledger({"1": {"course": "Generated", "learning": "Pending", "lesson": lesson}})
        self.write("PROGRESS.md", "# Missing index link")
        self.assertTrue(any("no link to registered lesson" in error for error in check_links(self.root)))

    def test_lesson_structure_requires_research_answer_and_experiment_design(self):
        base = "01-Test/Day03"
        lesson = self.write(f"{base}/README.md", """
# Day 3 · Demo

## 1. Knowledge Framework
Learn indexing.
### 学习时间安排
2 小时概念，4 小时实践与验收。
## 2. Fundamentals
Indices.
## 3. Prerequisites
Arrays.
## 4. Source Code Analysis
Explain the reference.
## 5. Project Practice
Run [demo](examples/demo.py).
~~~bash
python examples/demo.py
~~~
## 6. Experimental Research
Hypothesize and compare.
## 7. Research Extension
Find related operations.
## 8. Assessment
验收：解释索引和对照输出。[研究题](research_questions.md)
""".strip())
        self.write(f"{base}/examples/demo.py", 'print("PASS")')
        self.write(f"{base}/experiment_report.md", "# Report\n\nGPU validation pending")
        self.write(f"{base}/references.md", "# References\n\n[CUDA Guide](https://docs.nvidia.com/cuda/)")
        question = "\n".join((
            "## Research Question 1 · What changes?", "", "<details>",
            "### Hints", "Inspect the data.", "### Reference Answer", "Explain the mapping.",
            "### Further Discussion", "Change the shape.", "### Experiment Design", "Compare two cases.",
            "### Related Technologies", "Kernel launch.", "</details>",
        ))
        self.write(f"{base}/research_questions.md", question)
        self.assertEqual(validate_lesson(lesson.parent), [])
        self.write(f"{base}/research_questions.md", question.replace("Explain the mapping.", "")
                   .replace("Compare two cases.", ""))
        issues = validate_lesson(lesson.parent)
        self.assertTrue(any("Reference Answer" in issue for issue in issues))
        self.assertTrue(any("Experiment Design" in issue for issue in issues))


if __name__ == "__main__":
    unittest.main()
