# Multi-Agent Systems | 多 Agent 協作

A multi-agent system uses multiple agent instances or roles to divide work, exchange results, or review one another.

## Common topologies

- **Coordinator / workers** — A coordinator delegates bounded subtasks.
- **Pipeline** — Agents handle sequential stages.
- **Peer collaboration** — Agents exchange proposals or critique.
- **Supervisor** — A supervisor routes tasks and checks outputs.

## When it may help

- Subtasks are separable and can run independently.
- Different tools or permissions are needed for different roles.
- Parallel work materially reduces elapsed time.
- Independent review improves quality.

## When it may hurt

- Tasks are tightly coupled.
- Coordination overhead exceeds the work.
- Agents share ambiguous or conflicting state.
- Debugging cross-agent behavior becomes difficult.

## Design checklist

- Define each agent's responsibility and output schema.
- Define who owns the shared state.
- Set budgets for calls, tokens, and wall-clock time.
- Prevent circular delegation.
- Validate and reconcile outputs before taking action.

A multi-agent design should outperform a simpler baseline in measured results, not merely look more sophisticated.
