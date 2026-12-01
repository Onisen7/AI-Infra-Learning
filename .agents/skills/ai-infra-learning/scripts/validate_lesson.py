"""Check a new lesson's structure and supporting files."""

import argparse
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

from check_links import markdown_lines, targets


SECTIONS = (
    ("Knowledge Framework",),
    ("Fundamentals", "Fundamental Principles"),
    ("Prerequisites", "Just-in-Time Fundamentals"),
    ("Source Code Analysis",),
    ("Project Practice",),
    ("Experimental Research",),
    ("Research Extension",),
    ("Assessment",),
)
QUESTION_SECTIONS = (
    "Hints", "Reference Answer", "Further Discussion", "Experiment Design", "Related Technologies",
)
LESSON_HEADING = re.compile(r"^## ([1-8])\.\s+(.+)\s*$")
QUESTION = re.compile(r"^## Research Question(?:\s|$)")


def strips_markup(line):
    return line.strip().strip("*")


def numbered_sections(lines):
    sections = {}
    order = []
    current = None
    for line in lines:
        match = LESSON_HEADING.match(line)
        if match:
            current = int(match.group(1))
            order.append(current)
            sections[current] = (match.group(2).strip(), [])
        elif current is not None:
            sections[current][1].append(line)
    return order, sections


def research_issues(path):
    questions = []
    block = None
    for _, line in markdown_lines(path):
        if QUESTION.match(line):
            block = []
            questions.append(block)
        elif block is not None:
            block.append(line)
    errors = []
    if not questions:
        errors.append("research_questions.md needs at least one Research Question")
    for number, question in enumerate(questions, 1):
        sections = {}
        current = None
        for line in question:
            if line.startswith("### "):
                current = line[4:].strip()
                sections[current] = []
            elif current is not None:
                sections[current].append(line)
        for heading in QUESTION_SECTIONS:
            if not any(line.strip() and not line.lstrip().startswith("<") for line in sections.get(heading, [])):
                errors.append(f"Research Question {number} is missing content under {heading}")
    return errors


def validate_lesson(directory):
    paths = {name: directory / name for name in (
        "README.md", "research_questions.md", "experiment_report.md", "references.md",
    )}
    errors = [f"Missing or empty: {name}" for name, path in paths.items()
              if not path.is_file() or not path.stat().st_size]
    if errors:
        return errors

    lesson = paths["README.md"]
    lines = [line for _, line in markdown_lines(lesson)]
    title = re.fullmatch(r"Day(\d{2})", directory.name)
    if not title or not any(
        re.match(rf"^# Day 0?{int(title.group(1))}\s*[·:：–-]\s*\S", line) for line in lines
    ):
        errors.append("README.md needs a Day heading with the correct day number and topic")
    order, sections = numbered_sections(lines)
    if order != list(range(1, 9)):
        errors.append("README.md needs the eight ordered sections")
    for index, options in enumerate(SECTIONS, start=1):
        heading, body = sections.get(index, ("", []))
        if heading not in options or not any(line.strip() for line in body):
            errors.append(f"Section {index} needs the {options[0]} heading and content")

    framework = "\n".join(sections.get(1, ("", []))[1])
    schedule = re.search(r"^### 学习时间安排\s*$([\s\S]*?)(?=^### |\Z)", framework, re.MULTILINE)
    if not schedule or not re.search(r"\d[\d.–～ -]*\s*(?:分钟|小时|h\b|min\b)", schedule.group(1)):
        errors.append("Knowledge Framework needs a 学习时间安排 section with timed work")

    raw = lesson.read_text(encoding="utf-8")
    practice = re.search(r"^## 5\. Project Practice\s*\n([\s\S]*?)(?=^## [678]\. |\Z)", raw, re.MULTILINE)
    start = raw.count("\n", 0, practice.start(1)) + 1 if practice else 0
    stop = raw.count("\n", 0, practice.end(1)) + 1 if practice else 0
    sources = (urlsplit(value) for number, value in targets(lesson) if start <= number < stop)
    if not any(
        not source.scheme and not source.netloc
        and Path(source.path).suffix in (".cu", ".cpp", ".c", ".py", ".ipynb", ".ll", ".mlir", ".sh")
        and (directory / unquote(source.path)).is_file()
        for source in sources
    ):
        errors.append("Project Practice needs a link to an existing implementation or notebook")
    if not practice or not re.search(
        r"(?:^|\n)[ \t]*(```+|~~~+)(?!mermaid\b)[\w+-]*[ \t]*\n\s*\S[\s\S]*?\n[ \t]*\1",
        practice.group(1), re.I,
    ):
        errors.append("Project Practice needs a runnable command or code block")
    assessment = sections.get(8, ("", []))[1]
    if not any("验收" in line or "通过条件" in line or re.search(r"acceptance criteria", line, re.I)
               for line in assessment):
        errors.append("Assessment needs explicit acceptance criteria")
    if not any("research_questions.md" in line for line in assessment):
        errors.append("Assessment needs a link to the research questions")

    report = "\n".join(strips_markup(line) for _, line in markdown_lines(paths["experiment_report.md"]))
    if not re.search(r"GPU validation pending|Experiment (Pending|Verified)|实验状态.+(?:Pending|Verified)",
                     report, re.I):
        errors.append("experiment_report.md needs an explicit experiment status")
    if not any(value.startswith(("https://", "http://")) for _, value in targets(paths["references.md"])):
        errors.append("references.md needs at least one HTTP(S) source link")
    errors.extend(research_issues(paths["research_questions.md"]))
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lesson", type=Path)
    args = parser.parse_args()
    try:
        errors = validate_lesson(args.lesson)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    if errors:
        parser.exit(1, "\n".join(errors) + "\n")
    print("Lesson structure passed. Technical accuracy and test evidence require separate review.")


if __name__ == "__main__":
    main()
