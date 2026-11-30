"""Route two named job-search tasks to their application functions."""

# --8<-- [start:complete-program]
import json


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


# --8<-- [start:first-tool]
TOOLS = {
    "search_saved_jobs": "Find saved job postings by title, company, or location.",
}


def search_saved_jobs(keyword):
    """Return matching saved jobs without their private application notes."""
    if not isinstance(keyword, str) or not keyword.strip():
        return {"error": "Enter a word or phrase to search for."}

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
    return {"matches": matches}
# --8<-- [end:first-tool]


# --8<-- [start:second-tool]
TOOLS["get_application_deadline"] = (
    "Find the application deadline for a saved job by its exact title."
)


def get_application_deadline(job_title):
    """Return the deadline for one saved job title."""
    for job in SAVED_JOBS:
        if job_title.casefold() == job["title"].casefold():
            return {
                "title": job["title"],
                "deadline": job["deadline"],
            }
    return {"error": "Saved job not found."}
# --8<-- [end:second-tool]


# --8<-- [start:dispatch]
TOOL_HANDLERS = {
    "search_saved_jobs": search_saved_jobs,
    "get_application_deadline": get_application_deadline,
}


def dispatch_tool(name, arguments):
    """Send a prepared request to the matching application function."""
    handler = TOOL_HANDLERS.get(name)
    if handler is None:
        return {"error": f"Unknown tool: {name}"}
    if not isinstance(arguments, dict):
        return {"error": "Arguments must be an object."}
    expected_arguments = {
        "search_saved_jobs": {"keyword"},
        "get_application_deadline": {"job_title"},
    }
    if set(arguments) != expected_arguments[name]:
        return {"error": f"Arguments do not match the {name} tool."}
    if any(not isinstance(value, str) for value in arguments.values()):
        return {"error": f"Arguments do not match the {name} tool."}
    return handler(**arguments)
# --8<-- [end:dispatch]


DEMO_REQUESTS = [
    ("search_saved_jobs", {"keyword": "customer support"}),
    (
        "get_application_deadline",
        {"job_title": "Customer Support Associate"},
    ),
]


def main():
    print("Available tasks:")
    for name, description in TOOLS.items():
        print(f"- {name}: {description}")
    for name, arguments in DEMO_REQUESTS:
        result = dispatch_tool(name, arguments)
        print(json.dumps({"tool": name, "result": result}, indent=2))


if __name__ == "__main__":
    main()
# --8<-- [end:complete-program]
