"""Check repository-local Markdown links and course index links."""

import argparse
import os
from pathlib import Path
import re
import unicodedata
from urllib.parse import unquote, urlsplit

from progress_model import load_progress


INDEX = ("README.md", "AGENTS.md", "ROADMAP.md", "PROGRESS.md")
SKIP = {".git", ".venv", "venv", "node_modules", "__pycache__", ".ipynb_checkpoints"}
FENCE = re.compile(r"^\s*(````*|~~~+)")
INLINE_CODE = re.compile(r"(`+)(.*?)\1")
DESTINATION = r"""(?:<([^>\n]+)>|((?:\\.|[^\s()\\]|\([^()\n]*\))+))"""
LINK = re.compile(r"\]\(\s*" + DESTINATION + r"""(?:\s+["'][^"'\n]*["'])?\s*\)""")
REFERENCE = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*" + DESTINATION)
EXPLICIT_ANCHOR = re.compile(r"""<(?:a|span)\b[^>]*\b(?:id|name)=["']([^"']+)["']""")
HEADING = re.compile(r"^\s{0,3}#{1,6}\s+(.+?)(?:\s+#+)?\s*$")


def markdown_lines(path):
    active = None
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        marker = FENCE.match(line)
        if marker:
            fence = marker.group(1)
            if active is None:
                active = fence
                continue
            if fence[0] == active[0] and len(fence) >= len(active) and not line[marker.end():].strip():
                active = None
                continue
        if active is None:
            yield number, line


def targets(path):
    for number, line in markdown_lines(path):
        line = INLINE_CODE.sub("", line)
        for match in LINK.finditer(line):
            yield number, match.group(1) or match.group(2)
        reference = REFERENCE.match(line)
        if reference:
            yield number, reference.group(1) or reference.group(2)


def heading_anchors(path):
    anchors = set()
    slugs = set()
    for _, line in markdown_lines(path):
        anchors.update(EXPLICIT_ANCHOR.findall(line))
        heading = HEADING.match(line)
        if heading:
            label = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", heading.group(1))
            label = re.sub(r"<[^>]+>", "", label.casefold())
            slug = "".join(
                char if not char.isspace() else "-" for char in label
                if char.isspace() or char in "_-" or unicodedata.category(char)[0] in "LMN"
            )
            anchor = slug
            suffix = 1
            while anchor in slugs:
                anchor = f"{slug}-{suffix}"
                suffix += 1
            slugs.add(anchor)
    return anchors | slugs


def check_links(root, check_index=True):
    root = root.resolve()
    files = []
    for directory, folders, names in os.walk(root):
        folders[:] = sorted(folder for folder in folders if folder not in SKIP)
        files.extend(Path(directory) / name for name in sorted(names) if name.lower().endswith(".md"))

    errors = []
    if check_index:
        errors.extend(f"Missing index: {name}" for name in INDEX if not (root / name).is_file())
    anchors = {}
    linked = {}
    for path in files:
        resolved_links = linked.setdefault(path, set())
        for number, raw_target in targets(path):
            reference = urlsplit(raw_target)
            if reference.scheme or reference.netloc:
                continue
            destination = (path.parent / unquote(reference.path)).resolve() if reference.path else path
            location = f"{path.relative_to(root)}:{number}"
            if not destination.is_relative_to(root) or not destination.exists():
                errors.append(f"{location}: invalid local link {raw_target!r}")
                continue
            if destination.is_dir() and (destination / "README.md").is_file():
                destination = destination / "README.md"
            resolved_links.add(destination)
            if reference.fragment and destination.is_file() and destination.suffix.lower() == ".md":
                if destination not in anchors:
                    anchors[destination] = heading_anchors(destination)
                if unquote(reference.fragment) not in anchors[destination]:
                    errors.append(f"{location}: missing Markdown anchor {raw_target!r}")
    if check_index and (root / "progress.json").is_file():
        progress = load_progress(root)
        progress_links = linked.get(root / "PROGRESS.md", set())
        for record in progress["courses"].values():
            if lesson := record.get("lesson"):
                if (root / lesson).resolve() not in progress_links:
                    errors.append(f"PROGRESS.md has no link to registered lesson {lesson}")
        if root / "PROGRESS.md" not in linked.get(root / "README.md", set()):
            errors.append("README.md has no link to PROGRESS.md")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    try:
        errors = check_links(args.root)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    if errors:
        parser.exit(1, "\n".join(errors) + "\n")
    print("Relative Markdown links and index checks passed.")


if __name__ == "__main__":
    main()
