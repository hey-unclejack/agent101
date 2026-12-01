# Advanced: Pi's Permission Gate and Its Limits (Optional)

*Uncle Jack's Agent Notes · Source checked 2026-12-01 · Pi commit `e44181f237a1fbe641ce71055a79ff214530aba4` · 5–7 min read*

Does an agent ask before every action just because it has tools? Pi gives a useful answer: **no—not by default.** One of Pi's example extensions adds a check for selected Bash requests, but that is different from a permission prompt built into every tool call, and different again from isolating the program from the rest of the computer.

<!-- lesson-layer: plain -->

## Three controls that sound alike

I used to think “the agent has permission controls” meant there was one switch that decided what it could do. Looking at Pi made the layers easier to separate.

First, an application chooses which tools to offer. If an assistant has no email tool, it cannot ask that application to send email through that tool. This limits the available actions, but it does not decide whether each use of an available tool should proceed.

Second, an application can inspect a particular request before it runs. Pi's optional `permission-gate` extension does this for selected Bash command strings. Depending on the situation, it asks the person or blocks the request. That check is attached to the request path; it is not a universal prompt Pi shows before every tool call.

Third, the operating system or a container can limit what the running program can reach. This matters if a check is missing, incomplete, or mistaken. A folder the agent is told to work in does not, by itself, prevent the process from reading or changing other files.

Pi's security documentation says the coding agent runs with the permissions of the account that launched it and does not ask before every tool call. It also warns that extensions and child processes share those permissions unless a separate boundary limits them. These are claims about Pi's documented behavior at the cited version, not a description of every agent framework. [Pi security documentation](https://github.com/earendil-works/pi/blob/e44181f237a1fbe641ce71055a79ff214530aba4/packages/coding-agent/docs/security.md)

So the useful question is not just “Does it have a permission gate?” Ask what the gate sees, which actions it checks, and what limits the process if the gate fails. The extension is one useful checkpoint. It is not a safety wall around the computer.

<!-- lesson-layer: advanced -->

## What Pi's example checks

The source below is Pi's official example extension, pinned to commit `e44181f237a1fbe641ce71055a79ff214530aba4` and checked on 2026-12-01. It is an opt-in example, not a built-in prompt that appears before every Pi tool call.

The extension subscribes to the `tool_call` event, which lets it inspect a request before the tool runs. It immediately ignores calls whose tool is not `bash`. For Bash, it reads the requested command and checks it against a short set of patterns, such as commands involving `sudo` or broad file-permission changes. [Source: `permission-gate.ts`, lines 13–17](https://github.com/earendil-works/pi/blob/e44181f237a1fbe641ce71055a79ff214530aba4/packages/coding-agent/examples/extensions/permission-gate.ts#L13-L17)

If a pattern matches, the extension asks for a decision when an interactive UI is available. If there is no interactive UI, it blocks by default. A choice other than “Yes” also blocks the request; an affirmative choice lets the normal tool path continue. [Source: `permission-gate.ts`, lines 19–32](https://github.com/earendil-works/pi/blob/e44181f237a1fbe641ce71055a79ff214530aba4/packages/coding-agent/examples/extensions/permission-gate.ts#L19-L32)

That last step is easy to overread. “The extension did not block this request” does not mean “the command is safe.” The example only checks Bash, and only checks strings that match its selected patterns. A different command, a different tool, or a gap in the patterns may take another path. The example demonstrates where a request can be checked; it does not prove the check is complete.

It also does not create a separate security boundary. Pi's security guide says a working directory is not an access boundary, and distinguishes project trust—which controls loading project resources—from restrictions on tool access. Actual limits on files and other resources must come from the environment running Pi, such as a separately configured operating-system account or container. [Pi security documentation, lines 19–33](https://github.com/earendil-works/pi/blob/e44181f237a1fbe641ce71055a79ff214530aba4/packages/coding-agent/docs/security.md#L19-L33)

This is the distinction I keep: **a tool list controls what can be requested; a hook can check a request; an execution boundary limits what the process can reach.** They solve related problems, but one does not replace the others. Full approval experiences belong in Chapter 13, Human-in-the-Loop; deployment isolation is covered later in the course.

## References

- Pi, [Security](https://github.com/earendil-works/pi/blob/e44181f237a1fbe641ce71055a79ff214530aba4/packages/coding-agent/docs/security.md), checked 2026-12-01 at commit `e44181f237a1fbe641ce71055a79ff214530aba4`.
- Pi, [Permission gate extension example](https://github.com/earendil-works/pi/blob/e44181f237a1fbe641ce71055a79ff214530aba4/packages/coding-agent/examples/extensions/permission-gate.ts), checked 2026-12-01 at the same commit.
- Pi, [Extensions documentation](https://github.com/earendil-works/pi/blob/e44181f237a1fbe641ce71055a79ff214530aba4/packages/coding-agent/docs/extensions.md), checked 2026-12-01 at the same commit.
