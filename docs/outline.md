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
| 6. Agent Loop | Advanced: Dissecting Pi's Agent Loop (Optional) | `sections/06-agent-loop/advanced-pi-1-loop-boundary.md` | Read the `runLoop` implementation in Pi `v1.7.0`: how it requests a response, recognizes tool calls, returns results to context, and decides whether another turn is needed. Keep tool execution internals opaque. |
| 6. Agent Loop | Agent Loop: Pi (2) — Streaming and Continuation Around the Loop (Optional) | `sections/06-agent-loop/advanced-pi-2-one-run.md` | A deeper follow-up on streamed events, abort handling, steering and follow-up messages, and continuation hooks surrounding the core cycle; leave tool design to Chapter 7. |
| 7. Tool Use | Advanced: Following One Pi Tool Call (Optional) | `sections/07-tool-use/advanced-pi-1-tool-call.md` | Trace one Pi `v1.7.0` tool call from name lookup and argument validation through execution and result/error construction. Keep batches and permission policy out of scope. |
| 7. Tool Use | Advanced: How Pi Handles Tool Call Batches (Optional) | `sections/07-tool-use/advanced-pi-2-tool-call-batches.md` | Trace Pi `v1.7.0` batch policy selection, sequential preflight, sequential or concurrent execution, ordering of returned tool-result messages, and the per-tool sequential override. Leave detailed event streaming to Pi (2). |
| 8. Permissions and Guardrails | Advanced: Pi's Permission Gate and Its Limits (Optional) | `sections/08-permissions-and-guardrails/advanced-pi-permission-gate.md` | Trace a version-pinned Pi `tool_call` extension that asks or blocks before a Bash handler runs; distinguish the extension gate from tool availability and OS/container isolation. Leave full approval workflows and deployment guidance to Chapters 13 and 19. |
| 9. Planning and Task Decomposition | Advanced: Inside a TodoWrite Implementation (Optional) | `sections/09-planning-and-task-decomposition/advanced-todowrite-implementation.md` | Trace shareAI-lab's `s05_todo_write` at commit `448c75bb596917ad196cc1fb7558f459c5c50fdd`: how the manager validates and returns task state, how the tool joins dispatch, and how a three-round reminder is added to the loop. Separate reusable ideas from implementation-specific limits; do not teach inherited tools or hooks. |
| 9. Planning and Task Decomposition | Advanced: How Pi Keeps a To-Do List in Session History (Optional) | `sections/09-planning-and-task-decomposition/advanced-pi-todo-session-state.md` | Trace the official Pi `v1.7.0` todo extension: it returns task snapshots in tool-result details, reconstructs the in-memory list from the active session branch, and repeats reconstruction when the session tree changes. Distinguish extension behavior from Pi core; leave general session/context management to Chapter 10. |
| 10. Context Management | Advanced: How Pi Compacts Context (Optional) | `sections/10-context-management/advanced-pi-context-compaction.md` | Trace Pi `v1.7.0` coding-agent compaction: the threshold check, cut point over the active session projection, summary generation, persisted `CompactionEntry`, and reconstruction of the next model context from the summary and retained entries. Keep branch summarization, extension hooks, and provider-overflow recovery out of scope. Official source checked 2026-12-01. |
| 11. Memory | Advanced: How a Pi Memory Extension Connects Memory to Context (Optional) | `sections/11-memory/advanced-pi-memory-context-flow.md` | Trace `pi-memory` `v0.4.2`: how a model-invoked memory tool writes to durable Markdown files, and how a `before_agent_start` hook builds a bounded memory block for the next model request. Keep this third-party extension distinct from Pi core; leave semantic search internals, compaction handoff, and production privacy policy out of scope. Source checked 2026-12-01. |
| 12. Skills and On-Demand Knowledge | Advanced: How Pi Loads Skills on Demand (Optional) | `sections/12-skills-and-on-demand-knowledge/advanced-pi-skill-loading.md` | Trace Pi `v1.7.0` skill loading: discover and validate skill files, place only skill metadata in the system prompt, then load instructions through the model's file-reading path or explicit `/skill:name` expansion. Distinguish deterministic client steps from model selection; leave packages, script execution policy, and permissions out of scope. Official source checked 2026-12-02. |
| 14. Subagents | Advanced: How Pi's Subagent Extension Delegates Work (Optional) | `sections/14-subagents/advanced-pi-subagent-extension.md` | Trace the official Pi `v1.7.0` subagent extension: how it starts a separate Pi process for a delegated task, reports progress, collects the result, and handles cancellation. Distinguish this extension from Pi core and from the general subagent pattern; keep implementation setup and UI rendering details out of scope. Source checked 2026-12-02. |

Each Pi reading must use a release tag or commit permalink and record the date
checked. Do not cite the moving `main` branch as the lasting source. Pi (1)
walks through the core `runLoop`; Pi (2) covers streaming and continuation
behavior that would overload that first reading. Chapter 7's first Pi
companion follows one tool call through lookup, validation, execution, and
result handling; the second traces batch execution and result ordering. Keep
permission policy out of scope. Pi is a case study,
not a definition of all agents. When published, provide a matching Traditional
Chinese page using the same stable slug and nest each optional page under its
parent chapter in MkDocs navigation.
