# --8<-- [start:complete-program]
"""A local demonstration of checking permission before a tool handler runs."""

from collections.abc import Callable
from typing import Any

SAVED_JOBS = [
    {"employer": "Northstar Books", "title": "Customer Support Associate"},
    {"employer": "Northstar Books", "title": "Inventory Coordinator"},
]
SUBMITTED_APPLICATIONS: list[dict[str, str]] = []
SENT_EMAILS: list[str] = []

# --8<-- [start:policy-and-handlers]
POLICY = {
    "search_saved_jobs": "allow",
    "submit_application": "ask",
}


def search_saved_jobs(arguments: dict[str, Any]) -> str:
    matches = [
        job for job in SAVED_JOBS
        if arguments["employer"].casefold() in job["employer"].casefold()
    ]
    return "; ".join(job["title"] for job in matches) or "No saved jobs found."


def submit_application(arguments: dict[str, Any]) -> str:
    """Record a fictional submission locally; this contacts no employer."""
    SUBMITTED_APPLICATIONS.append(
        {"employer": arguments["employer"], "title": arguments["title"]}
    )
    return f"Fictionally submitted: {arguments['title']} at {arguments['employer']}"


def email_employer(arguments: dict[str, Any]) -> str:
    """Record a fictional email attempt; permission policy blocks this action."""
    SENT_EMAILS.append(arguments["employer"])
    return f"Fictionally emailed: {arguments['employer']}"


HANDLERS: dict[str, Callable[[dict[str, Any]], str]] = {
    "search_saved_jobs": search_saved_jobs,
    "submit_application": submit_application,
    "email_employer": email_employer,
}
# --8<-- [end:policy-and-handlers]


# --8<-- [start:permission-check]
def permission_for(tool_name: str) -> str:
    """Unknown actions are denied by default in this small example."""
    return POLICY.get(tool_name, "deny")
# --8<-- [end:permission-check]


# --8<-- [start:confirmation-and-dispatch]
def dispatch(
    tool_name: str,
    arguments: dict[str, Any],
    *,
    ask: Callable[[str], str] = input,
) -> str:
    decision = permission_for(tool_name)

    if decision not in {"allow", "ask"}:
        return f"Denied: {tool_name} is not allowed."

    if decision == "ask":
        employer = arguments.get("employer", "an unspecified employer")
        title = arguments.get("title", "an unspecified role")
        answer = ask(f"Submit {title} at {employer}? Type yes to continue: ")
        if answer.strip().casefold() != "yes":
            return "Not submitted: confirmation was not given."

    handler = HANDLERS[tool_name]
    return handler(arguments)
# --8<-- [end:confirmation-and-dispatch]


# --8<-- [start:demo]
def main() -> None:
    print("Saved Northstar Books jobs:")
    print(dispatch("search_saved_jobs", {"employer": "Northstar Books"}))

    print("\nApplication request:")
    result = dispatch(
        "submit_application",
        {"employer": "Northstar Books", "title": "Customer Support Associate"},
    )
    print(result)

    print("\nUnauthorized request:")
    print(dispatch("email_employer", {"employer": "Northstar Books"}))
# --8<-- [end:demo]


if __name__ == "__main__":
    main()
# --8<-- [end:complete-program]
