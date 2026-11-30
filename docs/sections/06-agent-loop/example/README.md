# Agent Loop: live model with a local lookup

This program makes real calls to the OpenAI Responses API. The generic loop
receives two callbacks: one asks the model for its next turn, and one executes
a requested operation. The OpenAI adapter and the local pantry lookup sit
outside that loop.

The model gets one read-only function: it can request the example pantry's
milk count. Python reads a fixed in-memory record and returns the result for a
later model request. No pantry service is contacted and no shopping list is
changed.

## Requirements

- Python 3.10 or later
- An OpenAI API key with access to the selected model
- Internet access
- API requests may incur token charges. A run can make more than one model
  request; see [current pricing](https://developers.openai.com/api/docs/pricing).

## Install

From this directory, create and activate a virtual environment, then install
the pinned dependency:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows PowerShell, use `py -3 -m venv .venv`, then
`.venv\Scripts\Activate.ps1` before installing.

## Configure and run

Set the environment variable to your own key. Do not put the key in the
source file.

```bash
export OPENAI_API_KEY="YOUR_API_KEY"
python agent_loop.py
```

On Windows PowerShell:

```powershell
$env:OPENAI_API_KEY = "YOUR_API_KEY"
python agent_loop.py
```

The program asks whether to buy milk. The model may request the local pantry
lookup; Python returns the fixed count, and the model can then produce a
final response. The exact wording can vary. If the model does not request the
lookup or does not finish within three requests, the program may return a
different answer or report that the run stopped early.

## Verify without an API key

The unit tests replace the Responses client with prepared responses. They do
not contact the API, require a key, or incur token charges.

```bash
python -m unittest -v
```

The tests check that a tool result is sent with its call ID on the next model
request, a final response stops without running a tool, unknown tools are
rejected, and the loop stops at its request limit.

## Limitations

- The pantry is fixed teaching data, not a real inventory.
- A model's decision to request a function and its wording can vary. The tests
  verify the application flow, not live inference or answer quality.
- The OpenAI SDK, Responses API items, function schema, and continuation ID
  are provider-specific. Other providers may represent the exchange
  differently or run some tools on their own service.
- The request cap is a small stop condition, not a complete production
  policy. This example does not add retries, persistent conversations,
  side-effecting tools, or a full security design.
