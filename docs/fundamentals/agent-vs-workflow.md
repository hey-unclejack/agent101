# Agent vs Workflow | Agent 與傳統流程

The key design choice is not “agent or no agent?” It is **where flexibility is valuable and where deterministic control is safer**.

| Dimension | Deterministic workflow | Agent |
|---|---|---|
| Control flow | Predefined | Dynamically selected |
| Predictability | Usually higher | More variable |
| Best for | Stable, repeatable processes | Ambiguous, adaptive tasks |
| Debugging | Often straightforward | Requires traces and step-level evaluation |
| Cost / latency | Usually lower | Can be higher |
| Failure handling | Explicit branches | May need re-planning and limits |

## Decision guide

Choose a workflow when:
- Steps and decision rules are known.
- Exact repeatability matters.
- Actions are high-impact and must be tightly controlled.
- A normal function or state machine is enough.

Choose an agent when:
- The task has ambiguous inputs or changing context.
- The next action depends on intermediate observations.
- Tool selection or iterative problem-solving adds value.
- Success can be evaluated and autonomy can be bounded.

## Hybrid is often best

Use deterministic code for permissions, validation, transactions, and critical state changes. Use an agent for interpretation, classification, planning, or selecting among approved actions.

> Rule of thumb: make the uncertain part intelligent; keep the safety-critical part deterministic.
