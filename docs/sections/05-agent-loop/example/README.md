# Agent Loop: local simulation

This no-dependency program shows a reusable application-side loop. The loop
receives two callbacks: one asks for the next model response, and one runs a
requested operation. The pantry lookup and scripted model are replaceable demo
adapters; neither is built into the loop.

The model is scripted so the run is deterministic. This is real execution of
the Python loop and local function, but it is not live LLM inference.

## Requirements

- Python 3.10 or later
- No package installation, account, API key, or internet connection

## Run

From this directory:

```bash
python3 agent_loop.py
```

Expected output:

```text
Question: Should I buy milk?
Milk: 0 cartons left. Add milk to the shopping list.
```

## Verify

Run the standard-library tests:

```bash
python3 -m unittest -v
```

The tests confirm that (1) the loop accepts a tool unrelated to the pantry
example, (2) a tool result reaches the next model turn, (3) a loop that never
finishes stops at its turn limit, and (4) the pantry adapter rejects an
unrecognized tool name.

If the model never returns a final response, the loop raises `RuntimeError`
with `Stopped before a final answer.` It does not return a normal answer.

## Limitations

- The model responses are scripted; this does not show an LLM choosing an
  action or interpreting its result.
- The response dictionaries are a tiny local teaching protocol, not an API
  format from a model provider.
- The pantry data is fixed in memory and is not a real shopping list.
- A turn cap is one stopping condition, not a complete production policy.
- Provider-hosted tools may use a different execution path.
