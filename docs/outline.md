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
| 6. Agent Loop | Agent Loop: A Pi Deep Dive (Optional) | `sections/06-agent-loop/advanced.md` | Trace the generic agent loop through selected parts of Pi's agent runtime, and distinguish reusable loop behavior from Pi-specific application behavior. |

The Pi reading must use a release tag or commit permalink and record the date
checked. Do not cite the moving `main` branch as the lasting source. Keep the
reading focused on the agent loop; explain tool execution only as a delegated
step and leave tool schemas, tool design, and tool implementation to Chapter 7.
Pi is a case study, not a definition of all agents. When published, provide the
matching Traditional Chinese page at `advanced.zh-TW.md` and nest the optional
page under its parent chapter in MkDocs navigation.
