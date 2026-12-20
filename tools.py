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


def add_course(name: str, lecturer: str, credits: int) -> str:
    """Add a new course to the course list.

    Use this only when the user explicitly asks to add/register a course
    and gives its name, lecturer and number of credits.
    Returns a confirmation message, or an error message if the input is invalid.
    """
    if not name.strip() or not lecturer.strip():
        return "Error: course name and lecturer must not be empty."
    if credits <= 0:
        return f"Error: credits must be a positive number, got {credits}."

    courses = _load(COURSES_FILE)
    courses.append({"name": name.strip(), "lecturer": lecturer.strip(), "credits": credits})
    _save(COURSES_FILE, courses)
    return f"Course '{name}' (lecturer: {lecturer}, {credits} credits) was added."


def add_note(course_name: str, note: str) -> str:
    """Save a free-text note about a course (reminder, tip, exam material...).

    Use this when the user asks to remember or write down something about a
    course that is not an assignment with a due date.
    """
    if not note.strip():
        return "Error: note text must not be empty."

    notes = _load(NOTES_FILE)
    notes.append({"course": course_name, "note": note.strip(), "date": get_today()})
    _save(NOTES_FILE, notes)
    return f"Note saved for course '{course_name}'."