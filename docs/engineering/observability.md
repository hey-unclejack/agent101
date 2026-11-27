# Observability | 可觀測性與追蹤

Agent runs are multi-step and often non-deterministic. A final answer alone is not enough to explain what happened.

## What to capture

- Run ID, user/task context (with sensitive data minimized).
- Model and prompt version.
- Step sequence and timestamps.
- Tool name, validated arguments, result status, and duration.
- Retry, timeout, approval, and error events.
- Token usage and estimated cost.
- Final outcome and evaluation result.

## Trace structure

```text
Agent Run
 ├── Model call
 ├── Tool call: search
 ├── Model call
 ├── Tool call: retrieve_document
 └── Final response
```

## Privacy and security

Redact secrets and unnecessary personal data. Restrict access to traces, define retention periods, and avoid logging credentials or full sensitive payloads. Observability must not become an uncontrolled data collection system.
