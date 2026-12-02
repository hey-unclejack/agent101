# Agent Loop: search saved jobs

This program makes real requests to the OpenAI Responses API. A reusable loop
connects the model response to one read-only search over a small, fictional
saved-job list. The model may ask for a search; Python performs it and returns
the matching title, company, and location.

The Northstar Books listing introduced in Chapter 5 is one of the sample
records. The program searches local records and displays the model's answer.

## Requirements

- Python 3.10 or later
- An OpenAI API key with access to the selected model
- Internet access
- API requests may incur token charges; a run may make several requests. Check
  [current pricing](https://developers.openai.com/api/docs/pricing).

The `openai` package version is pinned in `requirements.txt`.

## Install

Save [`agent_loop.py`](agent_loop.py), [`requirements.txt`](requirements.txt),
and [`test_agent_loop.py`](test_agent_loop.py) from the
[example directory](https://github.com/hey-unclejack/agent101/tree/main/docs/agent-notes/06-agent-loop/example)
in one folder. Open a terminal in that folder, then create and activate a
virtual environment and install the dependency.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows PowerShell, use `py -3 -m venv .venv`, then
`.venv\Scripts\Activate.ps1` before installing.

## Configure and run

Set your own key in the environment. Do not put it in the source file:

```bash
export OPENAI_API_KEY="YOUR_API_KEY"
python agent_loop.py
```

On Windows PowerShell:

```powershell
$env:OPENAI_API_KEY = "YOUR_API_KEY"
python agent_loop.py
```

The model is asked to find the saved Customer Support Associate opening and
identify its company and location. If it requests the search, the application
returns the matching fictional record and lets the model answer. Wording can
vary. The program stops with an error if the model has not answered after 3
requests.

## Verify without an API key

Run the tests from this directory:

```bash
python -m unittest -v
```

The tests replace the API client with prepared responses. They verify the
search result is returned to the next request, a final response stops the
loop, unknown tools and invalid search arguments are rejected, and the request
limit is enforced. They do not contact the API or incur charges.

## Limitations

- Both saved job records are fictional, fixed teaching data; this is not a
  live job search service.
- A model may skip the search, select it incorrectly, or describe the result
  inaccurately. The tests verify application flow, not live model quality.
- The OpenAI SDK, Responses API request fields, function schema, and response
  continuation are provider-specific. Other services may represent or run
  tools differently.
- The request limit is a small stop condition, not a complete production
  policy. The example has no retries, persistent conversation, job
  applications, or broader permission design.
