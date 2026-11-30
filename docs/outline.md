# Agent 101 Outline

1. What Is an Agent?
2. LLM vs Agent
3. Agent vs Workflow
4. Agent Architecture: Model and Harness
5. Making a Model Call
6. Agent Loop
7. Tool Use
8. Permissions and Guardrails
9. Planning and Task Decomposition
10. Context Management
11. Memory
12. Skills and On-Demand Knowledge
13. Human-in-the-Loop
14. Subagents
15. Task Systems and Background Work
16. Multi-Agent Systems
17. MCP and External Capabilities
18. Evaluation and Observability
19. Deployment and Operations
20. Integrated Agent Capstone

## Optional Companion Readings

Optional readings deepen a numbered chapter without becoming new curriculum
chapters. They do not change required chapter numbering, order, prerequisites,
publication-prefix checks, or the order of later required chapters. A missing
or unpublished optional reading must never block a later required chapter.

| Chapter | English title | Page | Focus |
| --- | --- | --- | --- |
| 6. Agent Loop | Agent Loop: Pi (1) — Reading Pi's Core Loop (Optional) | `sections/06-agent-loop/advanced-pi-1-loop-boundary.md` | Read the `runLoop` implementation in Pi `v1.7.0`: how it requests a response, recognizes tool calls, returns results to context, and decides whether another turn is needed. Keep tool execution internals opaque. |
| 6. Agent Loop | Agent Loop: Pi (2) — Streaming and Continuation Around the Loop (Optional) | `sections/06-agent-loop/advanced-pi-2-one-run.md` | A deeper follow-up on streamed events, abort handling, steering and follow-up messages, and continuation hooks surrounding the core cycle; leave tool design to Chapter 7. |

Each Pi reading must use a release tag or commit permalink and record the date
checked. Do not cite the moving `main` branch as the lasting source. Pi (1)
walks through the core `runLoop`; Pi (2) covers streaming and continuation
behavior that would overload that first reading. Keep tool execution internals,
tool schemas, and tool design for Chapter 7. Pi is a case study, not a
definition of all agents. When published, provide a matching Traditional
Chinese page using the same stable slug and nest each optional page under its
parent chapter in MkDocs navigation.
