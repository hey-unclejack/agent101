# Permissions and Guardrails: a local tool boundary

This local program demonstrates an application checking a request before its
tool handler runs. It allows a saved-job search, asks before a fictional
application submission, and denies a known email operation that the policy
does not authorize.
The prepared requests are fixtures, not model responses.

## Get the example

Save [permissions.py](permissions.py) and [test_permissions.py](test_permissions.py) in the same folder, or clone the [repository](https://github.com/hey-unclejack/agent101/tree/main/docs/agent-notes/08-permissions-and-guardrails/example) and open `docs/agent-notes/08-permissions-and-guardrails/example`. Run the commands below from that folder.

## Requirements

- Python 3.10 or later
- Python standard library only
- No installation, account, API key, network, or external service

## Run

From this directory:

```bash
python3 permissions.py
```

The program lists the saved Northstar Books jobs, then asks whether to submit
the fictional application. Type `yes` to see the simulated handler run, or
anything else to see the request stop. Finally, it denies an email operation
whose handler exists but lacks policy authorization.

With `yes`, the expected output is:

```text
Saved Northstar Books jobs:
Customer Support Associate; Inventory Coordinator

Application request:
Submit Customer Support Associate at Northstar Books? Type yes to continue: yes
Fictionally submitted: Customer Support Associate at Northstar Books

Unauthorized request:
Denied: email_employer is not allowed.
```

With `no`, the application request instead prints:

```text
Not submitted: confirmation was not given.
```

## Verify

Run the deterministic checks:

```bash
python3 -m unittest -v
```

The tests verify that search runs without asking, approval reaches the
simulated submission handler, declining does not reach it, a known but
unauthorized email operation does not reach its handler, an unknown action is
denied, and an invalid policy value fails closed.

## Limitations

- Job records and the submission handler are fictional and local. No employer
  receives an application.
- No model is called; the requests are written directly in the demonstration.
- The fixed policy does not check a person's identity, job-specific constraints,
  or changing context.
- The console question is not a production approval system. This example
  illustrates a check-before-handler boundary; it does not prove a deployed
  agent is secure.
