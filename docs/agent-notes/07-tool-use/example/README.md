# Tool Use: a job-search helper

This local program maps two prepared task requests to two read-only functions:
search saved jobs, then check the application deadline for one job. The
functions and dispatcher run for real against two fictional records. The
requests are fixtures; no model or job-board service is contacted.

The Northstar Books listing continues the example from Chapters 5 and 6.

## Get the example

Save [tool_use.py](tool_use.py) and [test_tool_use.py](test_tool_use.py) in the same folder, or clone the [repository](https://github.com/hey-unclejack/agent101/tree/main/docs/agent-notes/07-tool-use/example) and open `docs/agent-notes/07-tool-use/example`. Run the commands below from that folder.

## Requirements

- Python 3.10 or later
- Python standard library only
- No installation, account, API key, network, or external service

## Run

From this directory:

```bash
python3 tool_use.py
```

The output starts with the two available task names and includes a search
result and the matching deadline:

```text
Available tasks:
- search_saved_jobs: Find saved job postings by title, company, or location.
- get_application_deadline: Find the application deadline for a saved job by its exact title.
{
  "tool": "search_saved_jobs",
  "result": {
    "matches": [
      {
        "title": "Customer Support Associate",
        "company": "Northstar Books",
        "location": "Taipei"
      }
    ]
  }
}
{
  "tool": "get_application_deadline",
  "result": {
    "title": "Customer Support Associate",
    "deadline": "2027-12-15"
  }
}
```

## Verify

Run the deterministic tests:

```bash
python3 -m unittest -v
```

They check both handlers, unknown task names, non-object arguments, a missing
job, and an empty search phrase.

## Limitations

- The job titles, companies, dates, and locations are fictional and stored in
  memory.
- Prepared requests are not model responses. The program demonstrates the
  application's task map and functions, not whether a model chooses a task or
  writes a correct answer.
- The example does not contact a real job board, save or submit applications,
  or demonstrate permissions and approval policy.
