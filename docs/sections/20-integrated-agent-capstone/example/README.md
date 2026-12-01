# Job-search Agent capstone

This example connects one real model request to a read-only search over a
fictional local job catalog. After the Agent finishes, the application lets you
choose a displayed listing and asks before adding its ID to `shortlist.json`.
The model has no write tool.

## Requirements

- Python 3.10 or later
- An OpenAI API key with access to the model named in `capstone.py`
- Network access for the live model request
- Live requests may incur token-based charges

The `openai` SDK is pinned to version 3.60.0, the same version used in Chapter
6. Check the current [model documentation](https://developers.openai.com/api/docs/models/gpt-5.4-mini)
and [pricing](https://developers.openai.com/api/docs/pricing) before a live run.

## Install

From this directory, create a virtual environment and install the dependency.

macOS or Linux:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Windows PowerShell:

```powershell
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Configure and run

Set the key in your shell. Use your own key; do not place it in the source file
or commit it.

macOS or Linux:

```bash
export OPENAI_API_KEY="YOUR_API_KEY"
.venv/bin/python capstone.py
```

Windows PowerShell:

```powershell
$env:OPENAI_API_KEY = "YOUR_API_KEY"
.venv\Scripts\python.exe capstone.py
```

Enter a request such as “Find part-time jobs in Taipei.” The model may ask the
local search tool for matching fictional records, then write a summary. The
program shows the returned IDs and schedule fields. Enter one of those IDs to
continue, then answer `y` at the confirmation prompt to save it. Press Enter
to skip. An unknown or unshown ID is rejected without a write.

The answer wording can vary. The local catalog contains three fictional jobs;
it does not contact a job board. A listing with an unknown schedule is stored
as unknown and should not be described as a confirmed daytime role.

## Verify without a model call

Run the deterministic tests:

```bash
python3 -m unittest -v
```

The tests use prepared model turns and temporary files. They check search
filters, rejection of unknown tools and arguments, passing a tool result back
to the next model turn, the request limit, and that an invalid ID or declined
approval does not create a shortlist. The approval test writes only into a
temporary directory. Tests do not need a key, network access, or API credits.

## Limitations

- Listings are fictional local fixture data, not current job openings.
- The model may skip a search, choose unsuitable wording, or misstate a field.
  Check the displayed source records; tests do not grade live model quality.
- The shortlist is a local JSON file. The terminal confirmation is a teaching
  example, not an identity check or a production authorization system.
- The program does not contact employers or submit applications.
- The provider adapter uses the OpenAI Responses API. Other providers expose
  tool calls and continuation differently.
