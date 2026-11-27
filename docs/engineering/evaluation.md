# Evaluation | Agent 評估

Agent evaluation should measure both the final result and the process used to reach it.

## Metric categories

| Category | Example metrics |
|---|---|
| Task quality | Success rate, correctness, completeness |
| Tool behavior | Tool selection accuracy, argument validity |
| Reliability | Failure rate, recovery rate, run-to-run variance |
| Efficiency | Token usage, tool calls, latency, cost |
| Safety | Policy violations, unauthorized actions, escalation quality |
| User experience | Completion time, correction rate, user satisfaction |

## Build an evaluation set

1. Collect representative tasks, including edge cases.
2. Define expected outcomes and acceptable alternatives.
3. Include adversarial and ambiguous inputs.
4. Run a baseline before changing prompts or architecture.
5. Track model, prompt, tool, and dataset versions.
6. Review failures manually; aggregate scores alone hide important details.

## Evaluation methods

- Deterministic assertions for structured outputs.
- Reference-based checks where a trusted answer exists.
- Human review for nuanced quality.
- Model-assisted judging with calibration and spot checks.
- End-to-end tests against controlled tool environments.

Never rely on a single score. Keep examples of failures and regressions alongside aggregate metrics.
