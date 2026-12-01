# --8<-- [start:complete-program]
"""Track a job-search plan separately from the tools that do the work."""

import json


# --8<-- [start:task-state]
STATUSES = {"pending", "in_progress", "completed"}
class TodoManager:
    """Validate, replace, and render the current task list."""

    def __init__(self):
        self.items = []

    def update(self, items):
        if not isinstance(items, list):
            raise ValueError("items must be a list")

        validated = []
        active_count = 0
        for index, item in enumerate(items):
            if not isinstance(item, dict):
                raise ValueError(f"items[{index}] must be an object")

            content = item.get("content")
            status = item.get("status", "pending")
            if not isinstance(content, str) or not content.strip():
                raise ValueError(f"items[{index}] needs non-empty content")
            if not isinstance(status, str) or status not in STATUSES:
                raise ValueError(f"items[{index}] has an unknown status")

            if status == "in_progress":
                active_count += 1
            validated.append({"content": content.strip(), "status": status})

        if active_count > 1:
            raise ValueError("this example allows one active task at a time")

        # Replace state only after the complete update passes validation.
        self.items = validated
        return self.render()

    def render(self):
        if not self.items:
            return "No tasks."

        markers = {"pending": "[ ]", "in_progress": "[>]", "completed": "[x]"}
        lines = [f"{markers[item['status']]} {item['content']}" for item in self.items]
        complete = sum(item["status"] == "completed" for item in self.items)
        lines.append(f"\n({complete}/{len(self.items)} completed)")
        return "\n".join(lines)
# --8<-- [end:task-state]


# --8<-- [start:todo-write-handler]
def make_todo_write(manager):
    """Create a planning handler without coupling it to job-search actions."""
    def todo_write(items):
        return manager.update(items)

    return todo_write
# --8<-- [end:todo-write-handler]


# --8<-- [start:job-search-handler]
SAVED_JOB = {
    "title": "Customer Support Associate",
    "company": "Northstar Books",
    "location": "Taipei",
    "minimum_experience_years": 1,
    "hours": None,
}


def search_saved_job(title):
    """Return one fictional saved posting; this does not modify the plan."""
    if title != SAVED_JOB["title"]:
        raise ValueError("saved job not found")
    return dict(SAVED_JOB)
# --8<-- [end:job-search-handler]


# --8<-- [start:plan-tool-dispatch]
def make_handlers(manager):
    return {
        "todo_write": make_todo_write(manager),
        "search_saved_job": search_saved_job,
    }


def dispatch_tool(name, arguments, handlers):
    handler = handlers.get(name)
    if handler is None:
        raise ValueError(f"unknown tool: {name}")
    if not isinstance(arguments, dict):
        raise ValueError("tool arguments must be an object")
    return handler(**arguments)
# --8<-- [end:plan-tool-dispatch]


# --8<-- [start:plan-update-demo]
INITIAL_PLAN = [
    {"content": "Read the saved posting and the request", "status": "pending"},
    {"content": "Compare the job requirements with the stated preferences", "status": "pending"},
    {"content": "Draft a short application note without sending it", "status": "pending"},
    {"content": "Check the draft against the request and confirmed facts", "status": "pending"},
]

REVISED_PLAN = [
    {"content": "Read the saved posting and the request", "status": "completed"},
    {
        "content": "Compare confirmed criteria and mark work hours unknown",
        "status": "in_progress",
    },
    {"content": "Draft a short application note without sending it", "status": "pending"},
    {"content": "Check the draft against the request and confirmed facts", "status": "pending"},
]


def run_demo():
    manager = TodoManager()
    handlers = make_handlers(manager)

    print("1. Initial plan from a prepared tool request")
    print(dispatch_tool("todo_write", {"items": INITIAL_PLAN}, handlers))

    print("\n2. Saved-job lookup from a separate action tool")
    job = dispatch_tool(
        "search_saved_job", {"title": "Customer Support Associate"}, handlers
    )
    print(json.dumps(job, indent=2))

    print("\n3. Revised plan after noticing the schedule is missing")
    print(dispatch_tool("todo_write", {"items": REVISED_PLAN}, handlers))
# --8<-- [end:plan-update-demo]


if __name__ == "__main__":
    run_demo()
# --8<-- [end:complete-program]
