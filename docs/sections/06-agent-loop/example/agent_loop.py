"""A small client-side Agent Loop using one local read-only function."""

from dataclasses import dataclass
import json

# --8<-- [start:complete-program]
MODEL = "gpt-5.4-mini-2026-03-17"
MAX_MODEL_REQUESTS = 3
TASK = (
    "Find the Customer Support Associate job I saved and tell me the company "
    "and location. Use the saved-job search if you need the local record."
)

TOOLS = [
    {
        "type": "function",
        "name": "search_saved_jobs",
        "description": (
            "Search saved job postings by title, company, or location. "
            "Return matching titles, companies, and locations."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "keyword": {
                    "type": "string",
                    "description": "A word or phrase to find in saved postings.",
                }
            },
            "required": ["keyword"],
            "additionalProperties": False,
        },
        "strict": True,
    }
]

SAVED_JOBS = [
    {
        "title": "Customer Support Associate",
        "company": "Northstar Books",
        "location": "Taipei",
        "deadline": "2027-12-15",
    },
    {
        "title": "Operations Coordinator",
        "company": "Harbor Works",
        "location": "Taipei",
        "deadline": "2027-12-05",
    },
]


# --8<-- [start:turn-types]
@dataclass
class ToolCall:
    call_id: str
    name: str
    arguments: dict


@dataclass
class ToolResult:
    call_id: str
    output: str


@dataclass
class ModelTurn:
    state: object
    text: str
    tool_calls: list[ToolCall]
# --8<-- [end:turn-types]


# --8<-- [start:agent-loop]
def agent_loop(task, ask_model, execute_tool, max_requests=MAX_MODEL_REQUESTS):
    """Coordinate model turns without knowing the provider or example tool."""
    if max_requests < 1:
        raise ValueError("max_requests must be at least 1")

    state = None
    tool_results = []

    for request_number in range(max_requests):
        turn = ask_model(task, state, tool_results)

        if not turn.tool_calls:
            if not turn.text:
                raise RuntimeError("The model returned no final text.")
            return turn.text

        if len(turn.tool_calls) != 1:
            raise RuntimeError("This example handles one tool request per turn.")
        if request_number == max_requests - 1:
            break

        call = turn.tool_calls[0]
        result = execute_tool(call.name, call.arguments)
        state = turn.state
        tool_results = [ToolResult(call_id=call.call_id, output=result)]

    raise RuntimeError("Stopped before the model returned a final answer.")
# --8<-- [end:agent-loop]


# --8<-- [start:openai-adapter]
def ask_openai(task, state, tool_results, client):
    """Translate normalized loop input to and from the OpenAI Responses API."""
    if state is None:
        response = client.responses.create(
            model=MODEL,
            input=task,
            tools=TOOLS,
            parallel_tool_calls=False,
        )
    else:
        response = client.responses.create(
            model=MODEL,
            previous_response_id=state,
            input=[
                {
                    "type": "function_call_output",
                    "call_id": result.call_id,
                    "output": result.output,
                }
                for result in tool_results
            ],
            tools=TOOLS,
            parallel_tool_calls=False,
        )

    calls = []
    for item in response.output:
        if item.type == "function_call":
            arguments = json.loads(item.arguments)
            if not isinstance(arguments, dict):
                raise ValueError("Function arguments must be a JSON object.")
            calls.append(
                ToolCall(
                    call_id=item.call_id,
                    name=item.name,
                    arguments=arguments,
                )
            )

    return ModelTurn(
        state=response.id,
        text=response.output_text,
        tool_calls=calls,
    )
# --8<-- [end:openai-adapter]


# --8<-- [start:job-search-adapter]
def search_saved_jobs(keyword):
    """Search fictional saved postings and return a small result set."""
    if not isinstance(keyword, str) or not keyword.strip():
        raise ValueError("keyword must be a non-empty string.")

    term = keyword.casefold().strip()
    matches = []
    for job in SAVED_JOBS:
        searchable = " ".join(
            (job["title"], job["company"], job["location"])
        ).casefold()
        if term in searchable:
            matches.append({
                "title": job["title"],
                "company": job["company"],
                "location": job["location"],
            })
    return json.dumps(matches)


def execute_job_tool(name, arguments):
    """Run the one allowed, read-only search in the local teaching fixture."""
    if name != "search_saved_jobs":
        raise ValueError(f"Unknown tool: {name}")
    if not isinstance(arguments, dict) or set(arguments) != {"keyword"}:
        raise ValueError("search_saved_jobs requires only a keyword argument.")
    return search_saved_jobs(arguments["keyword"])


def run_agent(client, task=TASK):
    """Connect the generic loop to this example's provider and local tool."""
    def ask_model(task, state, tool_results):
        return ask_openai(task, state, tool_results, client)

    return agent_loop(task, ask_model, execute_job_tool)
# --8<-- [end:job-search-adapter]


def main():
    from openai import OpenAI

    client = OpenAI()
    print(run_agent(client))


if __name__ == "__main__":
    main()
# --8<-- [end:complete-program]
