# Agent Notes Outline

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
Page paths are relative to `docs/`.

| Chapter | English title | Page | Focus |
| --- | --- | --- | --- |
| 6. Agent Loop | 06. (Optional) Dissecting Pi's Agent Loop | `agent-notes/06-agent-loop/advanced-pi-1-loop-boundary.md` | Read the `runLoop` implementation in Pi `v1.7.0`: how it requests a response, recognizes tool calls, returns results to context, and decides whether another turn is needed. Keep tool execution internals opaque. |
| 6. Agent Loop | 06. (Optional) Pi: Streaming and Continuation Around the Agent Loop | `agent-notes/06-agent-loop/advanced-pi-2-one-run.md` | A deeper follow-up on streamed events, abort handling, steering and follow-up messages, and continuation hooks surrounding the core cycle; leave tool design to Chapter 7. |
| 7. Tool Use | 07. (Optional) Following One Pi Tool Call | `agent-notes/07-tool-use/advanced-pi-1-tool-call.md` | Trace one Pi `v1.7.0` tool call from name lookup and argument validation through execution and result/error construction. Keep batches and permission policy out of scope. |
| 7. Tool Use | 07. (Optional) How Pi Handles Tool Call Batches | `agent-notes/07-tool-use/advanced-pi-2-tool-call-batches.md` | Trace Pi `v1.7.0` batch policy selection, sequential preflight, sequential or concurrent execution, ordering of returned tool-result messages, and the per-tool sequential override. Leave detailed event streaming to Pi (2). |
| 8. Permissions and Guardrails | 08. (Optional) Pi's Permission Gate and Its Limits | `agent-notes/08-permissions-and-guardrails/advanced-pi-permission-gate.md` | Trace a version-pinned Pi `tool_call` extension that asks or blocks before a Bash handler runs; distinguish the extension gate from tool availability and OS/container isolation. Leave full approval workflows and deployment guidance to Chapters 13 and 19. |
| 9. Planning and Task Decomposition | 09. (Optional) Inside a TodoWrite Implementation | `agent-notes/09-planning-and-task-decomposition/advanced-todowrite-implementation.md` | Trace shareAI-lab's `s05_todo_write` at commit `448c75bb596917ad196cc1fb7558f459c5c50fdd`: how the manager validates and returns task state, how the tool joins dispatch, and how a three-round reminder is added to the loop. Separate reusable ideas from implementation-specific limits; do not teach inherited tools or hooks. |
| 9. Planning and Task Decomposition | 09. (Optional) How Pi Keeps a To-Do List in Session History | `agent-notes/09-planning-and-task-decomposition/advanced-pi-todo-session-state.md` | Trace the official Pi `v1.7.0` todo extension: it stores task state in tool-result details and rebuilds the list from the active session branch. Explain how shallow copies can change older results in the same process. Distinguish extension behavior from Pi core; leave general session/context management to Chapter 10. |
| 10. Context Management | 10. (Optional) How Pi Compacts Context | `agent-notes/10-context-management/advanced-pi-context-compaction.md` | Trace Pi `v1.7.0` coding-agent compaction: the threshold check, cut point over the active session projection, summary generation, persisted `CompactionEntry`, and reconstruction of the next model context from the summary and retained entries. Keep branch summarization, extension hooks, and provider-overflow recovery out of scope. Official source checked 2026-12-01. |
| 11. Memory | 11. (Optional) How a Pi Memory Extension Connects Memory to Context | `agent-notes/11-memory/advanced-pi-memory-context-flow.md` | Trace `pi-memory` `v0.4.2`: how a model-invoked memory tool writes to durable Markdown files, and how a `before_agent_start` hook loads a bounded memory block at the start of a later run. Keep this third-party extension distinct from Pi core; leave semantic search internals, compaction handoff, and production privacy policy out of scope. Source checked 2026-12-01. |
| 12. Skills and On-Demand Knowledge | 12. (Optional) How Pi Loads Skills on Demand | `agent-notes/12-skills-and-on-demand-knowledge/advanced-pi-skill-loading.md` | Trace Pi `v1.7.0` skill loading: discover and validate skill files, place only skill metadata in the system prompt, then load instructions through the model's file-reading path or explicit `/skill:name` expansion. Distinguish deterministic client steps from model selection; leave packages, script execution policy, and permissions out of scope. Official source checked 2026-12-02. |
| 14. Subagents | 14. (Optional) How Pi's Subagent Extension Delegates Work | `agent-notes/14-subagents/advanced-pi-subagent-extension.md` | Trace the official Pi `v1.7.0` subagent extension: how it starts a separate Pi process for a delegated task, reports progress, collects the result, and handles cancellation. Distinguish this extension from Pi core and from the general subagent pattern; keep implementation setup and UI rendering details out of scope. Source checked 2026-12-02. |
| 15. Task Systems and Background Work | 15. (Optional) How Pi Durable Resumes a Task | `agent-notes/15-task-systems-and-background-work/advanced-pi-durable-task-resume.md` | Trace the Pi Durable `v1.7.0` Reminder task from its persisted sleeping checkpoint through wake and completion. Explain the file-backed storage requirement for restart recovery and why a side effect before the terminal commit is not an exactly-once guarantee. Keep the experimental API caveat explicit; leave queues, deployment, subagents, and multi-agent coordination out of scope. Official source checked 2026-12-02. |
| 16. Multi-Agent Systems | 16. (Optional) How Pi Coordinates Subagent Tasks | `agent-notes/16-multi-agent-systems/advanced-pi-subagent-coordination.md` | Trace the official Pi `v1.7.0` subagent example's single, parallel, and chained task modes; how it tracks per-task progress/status, limits concurrency and output, and returns success or failure details to the coordinator. Focus on system-level coordination and result integration, not the child-process handoff already covered in Chapter 14. State that this is a coordinator-led extension example, not Pi core or peer-to-peer coordination. Source checked 2026-12-02. |
| 17. MCP and External Capabilities | 17. (Optional) How Pi Connects MCP Tools to Its Agent | `agent-notes/17-mcp-and-external-capabilities/advanced-pi-mcp-tool-bridge.md` | Trace official Pi `v1.7.0` at commit `fb0fe823539f6d04850f6e34748c01f01f212e1f`: the MCP client discovers a server tool, Pi's coding-agent extension adapts it into a Pi tool, and the adapter sends arguments and returns converted results. Explain tool exposure as Pi policy, not an MCP rule; state that this release implements MCP `2025-11-25` while Chapter 17's main lesson covers `2026-07-28`. Leave OAuth, transport internals, resource handling, and permission design out of scope. Source checked 2026-12-02. |
| 18. Evaluation and Observability | 18. (Optional) How Pi Makes Agent Runs Inspectable | `agent-notes/18-evaluation-and-observability/advanced-pi-run-events.md` | Trace Pi Agent Core's event boundaries at commit `8a2fe6a6d6a86f1524079755e3698d012176e841`: how run, turn, message, and tool events make one attempt inspectable. Distinguish an event stream from evaluation criteria, a grader, and persisted production telemetry; do not imply Pi evaluates its own task success. Source checked 2026-12-02. |
| 19. Deployment and Operations | 19. (Optional) How Pi Prepares and Verifies a Release | `agent-notes/19-deployment-and-operations/advanced-pi-release-process.md` | Trace Pi `v1.7.0` at commit `fb0fe823539f6d04850f6e34748c01f01f212e1f`: how a local release build and smoke checks gate publication, how a tag triggers CI verification and distribution, and how a failed publication is recovered without repeating the release script. This is a case study in releasing the Pi coding-agent software, not in staging traffic or monitoring an Agent service after launch. Source checked 2026-12-02. |

Each Pi reading must use a release tag or commit permalink and record the date
checked. Do not cite the moving `main` branch as the lasting source. Pi (1)
walks through the core `runLoop`; Pi (2) covers streaming and continuation
behavior that would overload that first reading. Chapter 7's first Pi
companion follows one tool call through lookup, validation, execution, and
result handling; the second traces batch execution and result ordering. Keep
permission policy out of scope. Pi is a case study,
not a definition of all agents. When published, provide a matching Traditional
Chinese page using the same stable slug and place each optional page as an
immediately following, numbered sibling link after its parent chapter in
MkDocs navigation.
