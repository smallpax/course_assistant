import sys
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_anthropic import ChatAnthropic

from tools import (
    get_today,
    get_courses,
    get_assignments,
    get_upcoming_deadlines,
    add_course,
    add_assignment,
    add_note,
)

load_dotenv()

MODEL = "claude-haiku-4-5-20251001"

SYSTEM_PROMPT = """You are a smart course assistant for a university student.
You manage their courses, assignments and notes using the available tools.
Never guess data - use the tools. After every change, tell the user what was saved.
Answer in the user's language, briefly.
Never add a course that already exists.
Never add an assignment to a course that does not exist."""

llm = ChatAnthropic(model=MODEL)

agent = create_agent(
    model=llm,
    tools=[get_today, get_courses, get_assignments, get_upcoming_deadlines,
           add_course, add_assignment, add_note],
    system_prompt=SYSTEM_PROMPT,
)


def ask(question: str) -> None:
    """Send one request to the agent and print the tools it called, in order."""
    print("=" * 70)
    print("USER:", question)
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})

    step = 1
    for message in result["messages"]:
        for call in getattr(message, "tool_calls", []) or []:
            print(f"  tool {step}: {call['name']}({call['args']})")
            step += 1

    print("AGENT:", result["messages"][-1].content)


REQUESTS = [
    "אילו קורסים אני לומד?",
    "הוסיפו את הקורס אתיקה, מרצה ד״ר דוד שטטר, 2 נק״ז",
    "לקורס אתיקה הוסיפו מטלה 'תרגיל בית 1' לתאריך 15.1, משקל 10",
    "הוסיפו את הקורס אתיקה שוב",
    "לקורס מערכות הפעלה הוסיפו מטלה 'תרגיל 1' לתאריך 20.1, משקל 5",
    "מה צריך להגיש בחודש הקרוב?",
    "מה המטלות בקורס AI-Driven Programming?",
    "ומתי צריך להגיש את הראשונה?",
]

if __name__ == "__main__":
    # python agent.py          -> all 6 requests
    # python agent.py 4 4 4    -> request 4, three times
    chosen = [int(n) for n in sys.argv[1:]] or range(1, len(REQUESTS) + 1)
    for n in chosen:
        ask(REQUESTS[n - 1])