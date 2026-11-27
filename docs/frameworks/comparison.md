# Agent Framework Comparison | 框架選型

This page is a decision framework, not a permanent ranking. Framework APIs, licensing, and capabilities change; verify current official documentation before adopting a tool.

## Evaluation dimensions

| Dimension | Questions |
|---|---|
| Orchestration | Can it model loops, branches, retries, and handoffs? |
| State | How is state persisted and resumed? |
| Tool integration | How are tools defined, validated, and secured? |
| Human approval | Can execution pause for review and resume safely? |
| Observability | Are traces, events, and failures inspectable? |
| Deployment | Does it fit the runtime and infrastructure? |
| Ecosystem | Are integrations maintained and documented? |
| Complexity | Does the abstraction reduce or add complexity? |

## Frameworks to explore

- **LangGraph** — Graph-oriented orchestration and stateful workflows.
- **CrewAI** — Role/task-oriented multi-agent orchestration.
- **Microsoft Agent Framework / AutoGen ecosystem** — Agent collaboration and orchestration patterns.

Treat these as starting points for investigation. Confirm project status and official migration guidance before making a production decision.

## Suggested experiment

Implement the same bounded task in a plain Python loop and one framework. Compare task success, latency, token usage, debugging effort, and failure recovery.
