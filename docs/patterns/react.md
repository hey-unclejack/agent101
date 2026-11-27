# ReAct Pattern | 推理與行動交替

ReAct combines reasoning and acting: the agent uses the current context to choose an action, observes the result, and continues.

## Conceptual loop

```text
Question / Goal
   ↓
Reason about next step
   ↓
Choose an action
   ↓
Execute tool
   ↓
Observe result
   └──────→ Continue or answer
```

## Why it helps

- Connects model decisions to external evidence.
- Allows the next step to depend on tool results.
- Supports iterative exploration and correction.

## Risks

- Repeated or unnecessary tool calls.
- Incorrect interpretation of tool output.
- Loops that do not converge.
- Prompt injection in retrieved content.

## Implementation notes

Set maximum iterations, validate tool calls, track observations, and define clear completion conditions. Keep private model reasoning separate from the auditable action trace; log decisions, tool inputs, outputs, and outcomes appropriate to your privacy policy.
