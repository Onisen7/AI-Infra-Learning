"""Preview or apply evidence-based updates to progress.json and PROGRESS.md."""

import argparse
from contextlib import contextmanager
import difflib
import json
from pathlib import Path
import subprocess
import tempfile

from progress_model import (
    SCOPES, check_day, course_inventory, load_progress, render_progress, validate_progress,
)


def verify_archival_commit(root, commit, lesson):
    if len(commit) != 40 or any(character not in "0123456789abcdef" for character in commit):
        raise ValueError("Expected a full merge commit SHA")
    for command in (
        ("merge-base", "--is-ancestor", commit, "refs/remotes/origin/main"),
        ("cat-file", "-e", f"{commit}:{lesson}"),
    ):
        result = subprocess.run(
            ("git", "-C", str(root), *command), capture_output=True, text=True, check=False
        )
        if result.returncode:
            raise ValueError("Archive needs a fetched origin/main containing the merge commit and lesson")


def change_progress(root, data, args):
    lessons, _, _ = course_inventory(root, data)
    day = check_day(args.day)
    if day not in lessons:
        raise ValueError(f"Day {day} needs an existing lesson before progress can be changed")
    key = str(day)
    record = data["courses"].get(key, {})
    if args.action == "register":
        if record.get("course", "Planned") == "Planned":
            data["courses"][key] = {
                **record, "course": "Generated", "learning": "Pending", "lesson": lessons[day],
            }
        return
    if record.get("course", "Planned") == "Planned":
        raise ValueError(f"Register Day {day} before updating progress")
    if args.action == "review":
        if record["course"] == "Generated":
            record["course"] = "Reviewed"
        record["review_evidence"] = args.evidence
    elif args.action == "archive":
        verify_archival_commit(root, args.merge_commit, record["lesson"])
        record["course"] = "Archived"
        record["archive"] = {"pr": args.pr, "commit": args.merge_commit}
    elif args.action == "start":
        if record["learning"] == "Pending":
            record["learning"] = "In Progress"
    elif args.action == "complete":
        if not args.confirm_user:
            raise ValueError("Completion requires the learner's explicit confirmation (--confirm-user)")
        if record["learning"] != "Completed":
            record["learning"] = "Completed"
            record["learning_evidence"] = args.evidence
    elif args.action == "experiment":
        experiments = record.setdefault("experiments", {})
        previous = experiments.get(args.experiment_id)
        if previous and previous["scope"] != args.scope:
            raise ValueError("Use separate experiment IDs for CPU, simulator, and GPU evidence")
        if previous and previous["status"] == "Experiment Verified" and not args.verified:
            raise ValueError("A pending run needs a new experiment ID when a verified run already exists")
        status = "Experiment Verified" if args.verified else "Experiment Pending"
        entry = {"scope": args.scope, "status": status, "summary": args.summary}
        if args.report:
            entry["report"] = args.report
        experiments[args.experiment_id] = entry


def atomic_write(path, contents):
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\n", dir=path.parent, delete=False
        ) as temporary:
            temporary_path = Path(temporary.name)
            temporary.write(contents)
        temporary_path.replace(path)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


@contextmanager
def progress_lock(root):
    lock = root / ".progress-update.lock"
    try:
        handle = lock.open("x", encoding="utf-8")
    except FileExistsError as error:
        raise ValueError("Progress update already locked; finish the active update before retrying") from error
    try:
        with handle:
            yield
    finally:
        lock.unlink()


def progress_changes(root, args):
    data = load_progress(root)
    path = root / "progress.json"
    previous_json = path.read_text(encoding="utf-8")
    previous_markdown = (root / "PROGRESS.md").read_text(encoding="utf-8")
    if args.action not in ("render", "check"):
        change_progress(root, data, args)
    else:
        course_inventory(root, data)
    validate_progress(root, data)
    current_json = previous_json
    if args.action not in ("render", "check"):
        current_json = json.dumps(data, indent=2, ensure_ascii=False) + "\n"

    paths = ("progress.json", "PROGRESS.md")
    changes = [
        (name, before, after)
        for name, before, after in zip(
            paths, (previous_json, previous_markdown), (current_json, render_progress(data))
        )
        if before != after
    ]
    return changes


def write_changes(root, changes):
    applied = []
    try:
        for name, before, after in changes:
            atomic_write(root / name, after)
            applied.append((name, before))
    except OSError:
        for name, before in reversed(applied):
            atomic_write(root / name, before)
        raise


def show_changes(changes):
    for name, before, after in changes:
        print("".join(difflib.unified_diff(
            before.splitlines(keepends=True), after.splitlines(keepends=True),
            fromfile=name, tofile=name,
        )), end="")


def make_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    actions = parser.add_subparsers(dest="action", required=True)
    for name in ("register", "review", "archive", "start", "complete", "experiment", "render"):
        subparser = actions.add_parser(name)
        if name != "render":
            subparser.add_argument("day", type=int)
        subparser.add_argument("--apply", action="store_true", help="Write changes (default: preview)")
        if name == "review":
            subparser.add_argument("--evidence", required=True)
        if name == "archive":
            subparser.add_argument("--pr", required=True)
            subparser.add_argument("--merge-commit", required=True)
        if name == "complete":
            subparser.add_argument("--confirm-user", action="store_true")
            subparser.add_argument("--evidence", default="学习者明确确认完成")
        if name == "experiment":
            subparser.add_argument("experiment_id")
            subparser.add_argument("--scope", required=True, choices=SCOPES)
            subparser.add_argument("--summary", required=True)
            subparser.add_argument("--report", help="Repository-relative path to evidence")
            subparser.add_argument("--verified", action="store_true", help="Record an actual run with evidence")
    actions.add_parser("check", help="Exit nonzero if the generated Markdown is stale")
    return parser


def main():
    parser = make_parser()
    args = parser.parse_args()
    try:
        if getattr(args, "apply", False):
            with progress_lock(args.root):
                changes = progress_changes(args.root, args)
                write_changes(args.root, changes)
            print(f"Updated {len(changes)} file(s).")
            return
        changes = progress_changes(args.root, args)
        show_changes(changes)
        if args.action == "check" and changes:
            parser.exit(1, "PROGRESS.md is stale. Run render --apply.\n")
        if not changes:
            print("Progress is up to date.")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
