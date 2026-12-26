import json
from dotenv import load_dotenv
from anthropic import Anthropic
import tools
load_dotenv()
client = Anthropic()


TOOLS_SCHEMAS = [
    {
        "name": "get_today",
        "description": "Gets the date of today and returns it in YYYY-MM-DD format",
        "input_schema":{
            "type":"object",
            "properties": {},
        },
    },
    {
        "name":"get_courses",
        "description": "Return all courses (name, lecturer, credits). Use it to answer which courses the user takes.",
        "input_schema":{
            "type": "object",
            "properties": {}   
        }
    },
    {
        "name": "get_assignments",
        "description": "Gets all the assignments of one course",
        "input_schema": {
            "type": "object",
            "properties": {
                "course_name": {"type": "string","description":"exact course name"}
            },
            "required": ["course_name"]
        }
    },          
]   

TOOL_FUNCTIONS = {
    "get_today": tools.get_today,
    "get_courses":tools.get_courses,
    "get_assignments": tools.get_assignments,   
}

def run_with_tools(user_message: str) -> str:
    messages = [{"role": "user", "content": user_message}]
    rounds = 0
    total_input = 0

    while True:
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1024,
            tools=TOOLS_SCHEMAS,
            messages=messages,
        )
        total_input += response.usage.input_tokens
        rounds += 1
        print(f"round {rounds}: stop_reason={response.stop_reason}, input_tokens={response.usage.input_tokens}")

        if response.stop_reason != "tool_use":
            print(f"the number of rounds is: {rounds} and the total input is: {total_input}")
            return "".join(block.text for block in response.content if block.type == "text")

        messages.append({"role": "assistant", "content": response.content})
        tool_results = []

        for block in response.content:
            if block.type == "tool_use":
                print(f"  -> calling {block.name}({block.input})")    
                result = TOOL_FUNCTIONS[block.name](**block.input)
                tool_results.append({
                    "type":        "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(result, ensure_ascii=False),
                })
                
        messages.append({"role": "user", "content": tool_results})



if __name__ == "__main__":
    print(run_with_tools("?אילו קורסים אני לומד"))
    print(run_with_tools("כמה מטלות יש לי בסך הכול, בכל הקורסים?"))