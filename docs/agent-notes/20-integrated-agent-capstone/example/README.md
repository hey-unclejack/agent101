# Job-search Agent capstone

This example uses the OpenAI Responses API and one read-only tool that searches
a fictional local job catalog. The first model request sends the text you
enter and requires a search. The next request sends the matching catalog
records to OpenAI as JSON. The catalog and `shortlist.json` are stored on your
computer. After the Agent finishes, the application handles your choice of
listing and confirmation locally. Use a sample request without personal
details.

## Requirements

- Python 3.10 or later
- An OpenAI API key with access to the model named in `capstone.py`
- Network access for the live model requests
- Live requests may incur token-based charges

The `openai` SDK is pinned to version 3.60.0, matching Chapter 6 in this course.
Check the current [model documentation](https://developers.openai.com/api/docs/models/gpt-5.4-mini)
and [pricing](https://developers.openai.com/api/docs/pricing) before a live run.

## Install

Save [`capstone.py`](capstone.py), [`requirements.txt`](requirements.txt), and
[`test_capstone.py`](test_capstone.py) from the
[example directory](https://github.com/hey-unclejack/agent101/tree/main/docs/agent-notes/20-integrated-agent-capstone/example)
in one folder. Open a terminal there, create a virtual environment, and
install the dependency.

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

Enter a request such as “Find part-time jobs in Taipei,” or press Enter to
use the default request. The first model response must ask for a search. The
program searches the local catalog and sends the matching records to the
model. The model can then answer or request another search. A successful run
uses at least two model requests, and the loop stops at four.

The program shows the returned IDs and schedule fields. Enter one of those
IDs, then answer `y` at the confirmation prompt to save it. Press Enter to skip
saving. An unknown or unshown ID is rejected without a write.

The answer wording can vary. The 3 fictional listings come from the local
catalog. The program preserves an unknown schedule for any listing without
one. The model should report that schedule as unknown.

## Verify without a model call

Run the deterministic tests:

```bash
python3 -m unittest -v
```

The tests use prepared model turns, a fake API client, and temporary files.
They check search filters, rejection of unknown tools and arguments, the
request limit, and which data goes into each of the API requests in a
one-search run. They also check that an invalid ID or declined approval does
not create a shortlist. The approval test writes only into a temporary
directory. Tests do not need a key, network access, or API credits.

## Limitations

- Listings are fictional local fixture data, not current job openings.
- The model may choose unsuitable search filters or misstate a field.
  Check the displayed source records; tests do not grade live model quality.
- The shortlist is a local JSON file. The terminal confirmation is a teaching
  example, not an identity check or a production authorization system.
- The program does not contact employers or submit applications.
- The provider adapter uses the OpenAI Responses API. Other providers expose
  tool calls and continuation differently.
