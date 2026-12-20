import json
from datetime import date
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
COURSES_FILE = DATA_DIR / "courses.json"
ASSIGNMENTS_FILE = DATA_DIR / "assignments.json"
NOTES_FILE = DATA_DIR / "notes.json"


def _load(path: Path) -> list:
    """Read a JSON list from disk. Missing file -> empty list."""
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _save(path: Path, data: list) -> None:
    """Write a JSON list to disk, keeping Hebrew readable."""
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_today() -> str:
    """Return today's date as YYYY-MM-DD.

    Use this whenever the user mentions a date without a year (e.g. "15.1"),
    or a relative time ("next month", "this week"), before calculating or
    saving any date. You do not know today's date without this tool.
    """
    return date.today().isoformat()


def get_courses() -> list:
    """Return all courses (name, lecturer, credits).

    Use this to answer which courses the user takes, and to find the exact
    course name before adding an assignment or a note to a course.
    """
    return _load(COURSES_FILE)