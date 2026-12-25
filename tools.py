import json
from datetime import date
from datetime import timedelta
from pathlib import Path
from langchain.tools import tool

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

@tool
def get_today() -> str:
    """Return today's date as YYYY-MM-DD.

    Use this whenever the user mentions a date without a year (e.g. "15.1"),
    or a relative time ("next month", "this week"), before calculating or
    saving any date. You do not know today's date without this tool.
    """
    return date.today().isoformat()

@tool
def get_courses() -> list:
    """Return all courses (name, lecturer, credits).

    Use this to answer which courses the user takes, and to find the exact
    course name before adding an assignment or a note to a course.
    """
    return _load(COURSES_FILE)

@tool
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
    for course in courses:
        if course["name"] == name.strip():
            return f"Error: course '{name}' already exists. Nothing was added."
    courses.append({"name": name.strip(), "lecturer": lecturer.strip(), "credits": credits})
    _save(COURSES_FILE, courses)
    return f"Course '{name}' (lecturer: {lecturer}, {credits} credits) was added."

@tool
def add_note(course_name: str, note: str) -> str:
    """Save a free-text note about a course (reminder, tip, exam material...).

    Use this when the user asks to remember or write down something about a
    course that is not an assignment with a due date.
    """
    if not note.strip():
        return "Error: note text must not be empty."

    notes = _load(NOTES_FILE)
    notes.append({"course": course_name, "note": note.strip(), "date": date.today().isoformat()})
    _save(NOTES_FILE, notes)
    return f"Note saved for course '{course_name}'."


@tool
def get_assignments(course_name: str) -> list | str:
    """Return all assignments of one course (title, due date, weight).

    Use this when the user asks what they have to submit in a specific
    course, or when each assignment's due date or weight is needed.
    The course name must match exactly, so call get_courses first if unsure.
    Returns a message if the course has no assignments.
    """

    assignments = _load(ASSIGNMENTS_FILE)
    matched_assignments = []

    for assignment in assignments:
        if(assignment["course"] == course_name):
            matched_assignments.append(assignment)
    
    if not matched_assignments:
        return f"No assignments found for course '{course_name}'."

    return matched_assignments


@tool
def add_assignment(course_name: str, title: str, due_date: str, weight: int) -> str:
    """Add a new assignment to a course.

    Use this only when the user explicitly asks to add an assignment and
    gives its course, title, due date and weight (percent of the grade, 1-100).
    The due date must be a full date in YYYY-MM-DD format. If the user gave
    a date without a year, call get_today first to work out the year.
    Returns a confirmation message, or an error message if the input is invalid.
    """
    assignments = _load(ASSIGNMENTS_FILE)
    course_names = [course["name"] for course in _load(COURSES_FILE)]
    if course_name not in course_names:
        return (f"Error: course '{course_name}' does not exist. "
                f"Existing courses: {', '.join(course_names)}. Nothing was added.")
    if weight <= 0 or weight > 100:
        return "Error: weight must be between 1 and 100."
        
    try:
        due = date.fromisoformat(due_date)
    except ValueError:
        return "Error: date must be YYYY-MM-DD"

    for assignment in assignments:
        if(assignment["course"] == course_name and assignment["title"] == title):
            return "Error: this course already has an assignment with that title."

    assignments.append({"course": course_name , "title": title, "due": due_date, "weight": weight })
    _save(ASSIGNMENTS_FILE,assignments)
    return f"Assignment added: Course:'{course_name}' Title: '{title}' Due date: '{due_date}' Weight: '{weight}'"


@tool
def get_upcoming_deadlines(days: int) -> list | str:
    """Return the assignments due from today up to the given number of days ahead.

    Use this when the user asks what is due soon, such as "this week"
    (7 days) or "next month" (30 days). Pass the number of days.
    Returns a message if nothing is due in that range.
    """
    assignments = _load(ASSIGNMENTS_FILE)
    today = date.today()
    delta = timedelta(days = days)
    end = today + delta
    valid_assignments = []
    for assignment in assignments:
        due = date.fromisoformat(assignment["due"])
        if (today <= due <= end):
            valid_assignments.append(assignment)

    if not valid_assignments:
        return f"No assignments due in the next {days} days."

    return valid_assignments
    
            

if __name__ == "__main__":
    # After @tool, tools are called with .invoke({...}) instead of f(...)
    # 1. Add a course (only once, so re-running doesn't create duplicates)
    test_course = "Algorithms"
    if not any(c["name"] == test_course for c in get_courses.invoke({})):
        print(add_course.invoke({"name": test_course, "lecturer": "Dr. Levi", "credits": 4}))

    # 2. Read it back
    print(get_courses.invoke({}))

    # 3. Assignments of a course that doesn't exist
    print(get_assignments.invoke({"course_name": "Basket Weaving"}))

    # Extra checks
    print(get_today.invoke({}))
    print(get_upcoming_deadlines.invoke({"days": 30}))
    print(add_course.invoke({"name": "Bad Course", "lecturer": "Someone", "credits": 0}))