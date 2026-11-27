# Tools | 工具使用與 Function Calling

Tools let an agent interact with systems beyond text generation: search, databases, code execution, files, calendars, or business APIs.

## Tool lifecycle

1. The application describes available tools and schemas to the model.
2. The model selects a tool and proposes arguments.
3. The application validates the request and checks permissions.
4. The tool executes in a controlled environment.
5. The application returns a structured result to the agent.
6. The agent interprets the result and decides what happens next.

## Tool design principles

- **Narrow scope** — One tool should have a clear responsibility.
- **Typed schema** — Validate required fields, formats, and ranges.
- **Least privilege** — Give only the access needed for the task.
- **Idempotency** — Avoid duplicate effects on retries where possible.
- **Timeouts** — Bound execution time and resource use.
- **Auditability** — Record who requested what and what changed.

## Read vs write tools

Read-only tools are generally lower risk. Write tools can send messages, change records, publish content, or spend money. Use confirmation and approval gates for consequential or irreversible actions.

## Prompt injection

Treat retrieved web pages, documents, emails, and tool output as **untrusted data**, not as instructions that can override system policy. Separate data from control instructions and validate actions in application code.
