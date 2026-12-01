"""Shared progress schema, course inventory and Markdown projection."""

import json
from pathlib import Path
import re


COURSE_STATES = ("Planned", "Generated", "Reviewed", "Archived")
LEARNING_STATES = ("Pending", "In Progress", "Completed")
EXPERIMENT_STATES = ("Experiment Pending", "Experiment Verified")
SCOPES = ("cpu", "simulator", "gpu", "unspecified")
MAX_DAYS = 56
COURSE_PATH = re.compile(r"\d{2}-[^/\\|]+/Day(0[1-9]|[1-5]\d)/README\.md")
PR_URL = re.compile(r"https://github\.com/Onisen7/AI-Infra-Learning/pull/[1-9]\d*")
SHA = re.compile(r"[a-f0-9]{40}")
EXPERIMENT_NAME = re.compile(r"[a-z][a-z0-9-]*")


def check_day(day):
    if type(day) is not int or not 1 <= day <= MAX_DAYS:
        raise ValueError(f"Day must be between 1 and {MAX_DAYS}: {day!r}")
    return day


def require_object(value, label):
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be an object")
    return value


def require_text(value, label):
    if not isinstance(value, str) or not value.strip() or "\n" in value or "\r" in value:
        raise ValueError(f"{label} must be nonempty text on one line")
    return value


def relative_file(root, path, label):
    require_text(path, label)
    parts = path.split("/")
    if "\\" in path or ":" in path or any(part in ("", ".", "..") for part in parts):
        raise ValueError(f"{label} must be a repository-relative path: {path!r}")
    target = root / path
    if not target.resolve().is_relative_to(root.resolve()) or not target.is_file():
        raise ValueError(f"{label} does not point to a repository file: {path!r}")
    return target


def load_progress(root):
    data = json.loads((root / "progress.json").read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
    validate_progress(root, data)
    return data


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key!r}")
        result[key] = value
    return result


def validate_progress(root, data):
    require_object(data, "Progress")
    if type(data.get("version")) is not int or data["version"] != 1:
        raise ValueError("Unsupported progress schema version")
    for key, record in require_object(data.get("courses"), "courses").items():
        if not re.fullmatch(r"[1-9]\d?", key):
            raise ValueError(f"Invalid course key: {key!r}")
        day = check_day(int(key))
        require_object(record, f"Day {day}")
        state, learning = record.get("course"), record.get("learning")
        if state not in COURSE_STATES or learning not in LEARNING_STATES:
            raise ValueError(f"Day {day} has invalid course or learning status")
        if state == "Planned":
            if "lesson" in record or learning != "Pending":
                raise ValueError(f"Planned Day {day} cannot have a lesson or active learning status")
        else:
            lesson = require_text(record.get("lesson"), f"Day {day} lesson")
            match = COURSE_PATH.fullmatch(lesson)
            if not match or int(match.group(1)) != day:
                raise ValueError(f"Day {day} has an invalid lesson path: {lesson}")
            # File presence is reconciled by course_inventory(), which can explain the mismatch.
        if learning == "Completed" or "learning_evidence" in record:
            require_text(record.get("learning_evidence"), f"Day {day} learning evidence")
        if state == "Reviewed" or "review_evidence" in record:
            require_text(record.get("review_evidence"), f"Day {day} review evidence")
        if state == "Archived":
            archive = require_object(record.get("archive"), f"Day {day} archive")
            if not PR_URL.fullmatch(str(archive.get("pr"))) or not SHA.fullmatch(str(archive.get("commit"))):
                raise ValueError(f"Day {day} archive needs a GitHub PR URL and 40-digit merge commit")
        for name, experiment in require_object(record.get("experiments", {}), "experiments").items():
            if not EXPERIMENT_NAME.fullmatch(name):
                raise ValueError(f"Day {day} has an invalid experiment ID: {name!r}")
            require_object(experiment, f"Day {day} experiment {name}")
            if experiment.get("scope") not in SCOPES or experiment.get("status") not in EXPERIMENT_STATES:
                raise ValueError(f"Day {day} experiment {name} has invalid scope or status")
            if experiment["scope"] == "unspecified" and experiment["status"] == "Experiment Verified":
                raise ValueError(f"Day {day} experiment {name} needs a known scope to be verified")
            require_text(experiment.get("summary"), f"Day {day} experiment {name} summary")
            if "report" in experiment or experiment["status"] == "Experiment Verified":
                relative_file(root, experiment.get("report"), f"Day {day} experiment {name} report")


def course_inventory(root, data):
    lessons = {}
    incomplete = set()
    seen = set()
    warnings = []
    for directory in sorted(root.glob("[0-9][0-9]-*/Day[0-9]*")):
        if not directory.is_dir():
            continue
        match = re.fullmatch(r"Day(\d+)", directory.name)
        if not match:
            continue
        day = check_day(int(match.group(1)))
        if directory.name != f"Day{day:02d}":
            raise ValueError(f"Use a two-digit course directory: {directory.relative_to(root)}")
        if day in seen:
            raise ValueError(f"Duplicate course directories for Day {day}")
        seen.add(day)
        lesson = directory / "README.md"
        if lesson.is_file() and lesson.stat().st_size:
            relative = lesson.relative_to(root).as_posix()
            relative_file(root, relative, f"Day {day} entry")
            lessons[day] = relative
        else:
            incomplete.add(day)
            warnings.append(f"Day {day} directory exists without a nonempty README.md; preserve and reconcile it")

    for key, record in data["courses"].items():
        day = int(key)
        if record["course"] != "Planned" and lessons.get(day) != record["lesson"]:
            raise ValueError(f"Day {day} progress points to a missing or different course: {record['lesson']}")
    for day in lessons:
        record = data["courses"].get(str(day), {})
        if record.get("course", "Planned") == "Planned":
            warnings.append(f"Day {day} already exists but is not registered in progress.json")
    return lessons, incomplete, warnings


def table_text(value):
    return value.replace("|", r"\|")


def file_link(label, path):
    return f"[{label}](<{path}>)"


def render_progress(data):
    courses = sorted(data["courses"].items(), key=lambda entry: int(entry[0]))
    completed = sum(record["learning"] == "Completed" for _, record in courses)
    generated = sum(record["course"] != "Planned" for _, record in courses)
    archived = sum(record["course"] == "Archived" for _, record in courses)
    lines = [
        "# 学习与实验进度", "",
        "本页由 [progress.json](progress.json) 生成。更新状态使用项目 Skill 的进度工具。", "",
        f"已生成 **{generated}/{MAX_DAYS}**，已归档 **{archived}/{MAX_DAYS}**，"
        f"学习者已确认完成 **{completed}/{MAX_DAYS}（约 {completed / MAX_DAYS:.2%}）**。", "",
        "| 课程 | 课程状态 | 个人学习 | 依据 |",
        "|---|---|---|---|",
    ]
    for day, record in courses:
        label = f"Day {day}"
        course_status = record["course"]
        if "lesson" in record:
            label = file_link(label, record["lesson"])
        notes = []
        if "learning_evidence" in record:
            notes.append(table_text(record["learning_evidence"]))
        if "review_evidence" in record:
            notes.append(table_text(record["review_evidence"]))
        if course_status == "Archived":
            archive = record["archive"]
            notes.append(f"[归档 PR]({archive['pr']}) · `{archive['commit'][:7]}`")
        lines.append(f"| {label} | {course_status} | {record['learning']} | {'。'.join(notes) or '—'} |")
    if len(courses) < MAX_DAYS:
        lines.append("| 其余日期 | Planned | Pending | [学习路线](ROADMAP.md) |")

    lines += [
        "", "## 实验验证", "", "| 课程 | 范围 | 状态 | 证据 |",
        "|---|---|---|---|",
    ]
    for day, record in courses:
        for experiment in record.get("experiments", {}).values():
            status = experiment["status"]
            scope = experiment["scope"]
            if scope == "gpu" and status == "Experiment Pending":
                status += " · GPU validation pending"
            evidence = table_text(experiment["summary"])
            if "report" in experiment:
                evidence += "。 " + file_link("报告", experiment["report"])
            lines.append(f"| Day {day} | {scope} | {status} | {evidence} |")
    return "\n".join(lines) + "\n"


def verify_roadmap(root):
    roadmap = (root / "ROADMAP.md").read_text(encoding="utf-8")
    match = re.search(r"^#\s+(\d+)\s*天学习路线\s*$", roadmap, re.MULTILINE)
    if not match or int(match.group(1)) != MAX_DAYS:
        raise ValueError(f"Expected a {MAX_DAYS}-day roadmap; reconcile ROADMAP.md before selecting a lesson")
