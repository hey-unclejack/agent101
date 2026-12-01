# Northstar MCP Job Search Demo

This local example shows an MCP client discovering and calling a tool exposed
by a separate server process. The server searches fictional Northstar Books
job listings kept in the program. It does not call a real job board or a
language model.

## Requirements

- Python 3.11 or later
- The `mcp` Python SDK `2.3.0`
- No account, API key, network service, or model access

## Install

From this directory, create and activate a virtual environment, then install
the pinned dependency:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`.

## Run

```bash
python mcp_job_demo.py
```

The client starts the same file as a child process in server mode, lists the
available MCP tool, calls `search_jobs` for Taipei, and prints:

```json
[
  {
    "title": "Bookshop Operations Assistant",
    "city": "Taipei",
    "schedule": "day shift"
  },
  {
    "title": "Editorial Assistant",
    "city": "Taipei",
    "schedule": "hybrid"
  }
]
```

## Verify

The program exits with status 0 and prints exactly the two Taipei sample roles.
If the server does not list `search_jobs` or the tool reports an error, the
program exits with an error instead.

## Limits

This demonstrates a real local MCP client/server exchange over stdio with
fictional in-memory data. It does not demonstrate a model selecting a tool,
remote hosting, authentication, user approval, or live job-board results.
