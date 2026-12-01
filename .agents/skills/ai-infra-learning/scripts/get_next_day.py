"""Report the next missing course, or resolve a requested day, without writes."""

import argparse
import json
from pathlib import Path

from progress_model import check_day, course_inventory, load_progress, MAX_DAYS, verify_roadmap


def course_status(root, requested=None, reserved=()):
    verify_roadmap(root)
    data = load_progress(root)
    lessons, incomplete, warnings = course_inventory(root, data)
    reserved = {check_day(day) for day in reserved}
    missing = sorted(set(range(1, MAX_DAYS + 1)) - lessons.keys())
    available = [day for day in missing if day not in reserved and day not in incomplete]
    if requested is not None:
        check_day(requested)
        day = requested
        if day in lessons:
            outcome = "exists"
        elif day in reserved:
            outcome = "reserved"
        elif day in incomplete:
            outcome = "reconcile"
        else:
            outcome = "generate"
    else:
        day = available[0] if available else None
        if day is not None:
            outcome = "generate"
        elif not missing:
            outcome = "complete"
        elif incomplete - reserved:
            outcome = "reconcile"
        else:
            outcome = "waiting"
    course = data["courses"].get(str(day), {})
    previous = data["courses"].get(str(day - 1), {}) if day and day > 1 else None
    return {
        "outcome": outcome,
        "day": day,
        "lesson": lessons.get(day),
        "course_status": course.get("course", "Generated" if day in lessons else "Planned") if day else None,
        "experiments": course.get("experiments", {}),
        "previous_learning": previous.get("learning", "Pending") if previous is not None else None,
        "next_available": available[0] if available else None,
        "generated": len(lessons),
        "archived": sum(item["course"] == "Archived" for item in data["courses"].values()),
        "completed": sum(item["learning"] == "Completed" for item in data["courses"].values()),
        "reserved_days": sorted(reserved),
        "incomplete_days": sorted(incomplete),
        "warnings": warnings,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--day", type=int)
    parser.add_argument("--reserved-day", type=int, action="append", default=[])
    args = parser.parse_args()
    try:
        result = course_status(args.root, args.day, args.reserved_day)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
