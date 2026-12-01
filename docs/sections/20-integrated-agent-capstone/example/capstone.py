"""A small job-search Agent with a read-only tool and an approved local save."""

from dataclasses import dataclass
import json
from pathlib import Path

# --8<-- [start:catalog-and-tool]
MODEL = "gpt-5.4-mini-2026-03-17"
MAX_MODEL_REQUESTS = 4
DEFAULT_TASK = (
    "Find part-time jobs in Taipei. Tell me the schedule when the listing "
    "states it, and say when it is unknown."
)
INSTRUCTIONS = (
    "Help with this job search using the local search_jobs tool. Search before "
    "recommending listings, report only details found in its results, and say "
    "when a field such as schedule is not listed. Never claim that a job is "
    "currently available."
)

TOOLS = [
    {
        "type": "function",
        "name": "search_jobs",
        "description": "Search the local job sample by location and job type.",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {"type": "string"},
                "job_type": {"type": "string"},
            },
            "required": ["location", "job_type"],
            "additionalProperties": False,
        },
        "strict": True,
    }
]

JOBS = [
    {
        "id": "NS-101",
        "title": "Customer Support Associate",
        "company": "Northstar Books",
        "location": "Taipei",
        "job_type": "part-time",
        "schedule": "daytime",
    },
    {
        "id": "HW-207",
        "title": "Store Assistant",
        "company": "Harbor Works",
        "location": "Taipei",
        "job_type": "part-time",
        "schedule": None,
    },
    {
        "id": "NS-302",
        "title": "Operations Coordinator",
        "company": "Northstar Books",
        "location": "Taipei",
        "job_type": "full-time",
        "schedule": "daytime",
    },
]


def search_jobs(location, job_type):
    """Return local fictional listings matching exact location and job type."""
    if not isinstance(location, str) or not location.strip():
        raise ValueError("location must be a non-empty string.")
    if not isinstance(job_type, str) or not job_type.strip():
        raise ValueError("job_type must be a non-empty string.")

    return [
        dict(job)
        for job in JOBS
        if job["location"].casefold() == location.strip().casefold()
        and job["job_type"].casefold() == job_type.strip().casefold()
    ]


# --8<-- [end:catalog-and-tool]


# --8<-- [start:approval-gate]
def save_selected_job(job_id, visible_ids, path, ask):
    """Save a previously shown job only after the user confirms."""
    if job_id not in visible_ids:
        return "Not saved: choose an ID from the displayed search results."

    job = next(item for item in JOBS if item["id"] == job_id)
    answer = ask(f"Save {job['title']} at {job['company']}? [y/N] ")
    if answer.strip().casefold() != "y":
        return "Not saved: approval was declined."

    saved = []
    if path.exists():
        saved = json.loads(path.read_text(encoding="utf-8"))
    if job_id not in saved:
        saved.append(job_id)
    path.write_text(json.dumps(saved, indent=2) + "\n", encoding="utf-8")
    return f"Saved {job_id} to {path}."


def offer_shortlist(visible_ids, path, ask=input):
    """Let the user select and approve a local shortlist update."""
    if not visible_ids:
        return "No search results to save."

    job_id = ask("Enter a displayed job ID to save, or press Enter to skip: ")
    if not job_id.strip():
        return "No shortlist change."
    return save_selected_job(job_id.strip(), visible_ids, path, ask)


# --8<-- [end:approval-gate]


# --8<-- [start:agent-loop]
@dataclass
class ToolCall:
    call_id: str
    name: str
    arguments: dict


@dataclass
class ModelTurn:
    state: str
    text: str
    tool_calls: list[ToolCall]


@dataclass
class ToolResult:
    call_id: str
    output: str


def agent_loop(task, ask_model, execute_tool, max_requests=MAX_MODEL_REQUESTS):
    """Run model turns, registered tool work, and a bounded stopping rule."""
    state = None
    results = []

    for request_number in range(max_requests):
        turn = ask_model(task, state, results)
        if not turn.tool_calls:
            if not turn.text:
                raise RuntimeError("The model returned no final text.")
            return turn.text

        if len(turn.tool_calls) != 1:
            raise RuntimeError("This example handles one tool request per turn.")
        if request_number == max_requests - 1:
            break

        call = turn.tool_calls[0]
        output = execute_tool(call.name, call.arguments)
        state = turn.state
        results = [ToolResult(call_id=call.call_id, output=output)]

    raise RuntimeError("Stopped at the model-request limit before a final answer.")


def ask_openai(task, state, results, client):
    """Translate one loop step to and from the OpenAI Responses API."""
    if state is None:
        response = client.responses.create(
            model=MODEL,
            instructions=INSTRUCTIONS,
            input=task,
            tools=TOOLS,
            tool_choice="required",
            parallel_tool_calls=False,
        )
    else:
        response = client.responses.create(
            model=MODEL,
            instructions=INSTRUCTIONS,
            previous_response_id=state,
            input=[
                {
                    "type": "function_call_output",
                    "call_id": result.call_id,
                    "output": result.output,
                }
                for result in results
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
            calls.append(ToolCall(item.call_id, item.name, arguments))

    return ModelTurn(response.id, response.output_text, calls)


def make_search_executor(visible_ids):
    """Expose exactly one local read tool and remember its returned IDs."""
    def execute_tool(name, arguments):
        if name != "search_jobs":
            raise ValueError(f"Unknown tool: {name}")
        if not isinstance(arguments, dict) or set(arguments) != {"location", "job_type"}:
            raise ValueError("search_jobs requires location and job_type only.")

        results = search_jobs(arguments["location"], arguments["job_type"])
        visible_ids.update(job["id"] for job in results)
        return json.dumps(results)

    return execute_tool


def run_agent(client, task, execute_tool):
    def ask_model(task, state, results):
        return ask_openai(task, state, results, client)

    return agent_loop(task, ask_model, execute_tool)


# --8<-- [end:agent-loop]


# --8<-- [start:complete-program]
def main():
    from openai import OpenAI

    client = OpenAI()
    task = input(f"What jobs should I search for? [{DEFAULT_TASK}] ").strip()
    task = task or DEFAULT_TASK
    visible_ids = set()
    execute_tool = make_search_executor(visible_ids)

    answer = run_agent(client, task, execute_tool)
    print(f"\nAgent: {answer}")

    if visible_ids:
        print("\nLocal sample records you can save:")
        for job in JOBS:
            if job["id"] in visible_ids:
                schedule = job["schedule"] or "not listed"
                print(f"- {job['id']}: {job['title']} — schedule: {schedule}")

    result = offer_shortlist(visible_ids, Path("shortlist.json"))
    print(result)


if __name__ == "__main__":
    main()
# --8<-- [end:complete-program]
