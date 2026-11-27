# Agent Architecture | Agent 架構

A practical agent is more than an LLM prompt. It is a system composed of instructions, model inference, state, tools, control flow, and an execution environment.

## Conceptual architecture

```mermaid
flowchart TD
    U[User / Trigger] --> O[Orchestrator]
    O --> C[Context Builder]
    C --> M[Model]
    M --> D{Next step?}
    D -->|Tool call| G[Guardrails & Permissions]
    G --> T[Tool / API]
    T --> R[Tool result]
    R --> O
    D -->|Need more info| H[Human input]
    H --> O
    D -->|Complete| A[Final response]
    S[(State / Memory)] <--> O
    S <--> C
    E[Logs & Evaluation] -.-> O
    E -.-> T
```

## Main building blocks

| Component | Responsibility | Design question |
|---|---|---|
| Model | Interpret, reason, generate actions | Which model is sufficient? |
| Instructions | Define role, goals, constraints | Are rules explicit and testable? |
| Orchestrator | Controls the agent loop | Who decides the next step? |
| Tools | Connect to external systems | What can the agent read or change? |
| State | Tracks current task progress | What must survive between turns? |
| Memory | Stores useful information over time | What should be remembered and forgotten? |
| Guardrails | Enforce safety and boundaries | Which actions need approval? |
| Observability | Records execution and outcomes | Can failures be diagnosed? |

## Control loop 控制循環

A common cycle is **observe → reason → act → observe**. The loop needs explicit limits:

- Maximum number of steps or tool calls.
- Time and token budgets.
- Allowed tools and argument validation.
- Stop conditions and escalation paths.
- Human approval for consequential actions.

## Architecture is a set of trade-offs

A single agent is often easier to debug than a multi-agent system. External memory can improve continuity but adds retrieval errors and privacy concerns. More tools expand capability while increasing the attack surface.

Start simple, measure actual failure modes, and add components only when they solve a demonstrated problem.
