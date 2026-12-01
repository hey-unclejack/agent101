# Advanced: How Pi's Subagent Extension Delegates Work (Optional)

*Uncle Jack's Agent Notes · Pi `v1.7.0` · Source checked 2026-12-02 · About 8 minutes*

Pi's repository includes a subagent example, but it is an **extension**—an
add-on that changes Pi's behavior—not a built-in feature of Pi core. It
registers a `subagent` tool that can start a separate Pi process, pass it a
task, and return the child's output to the parent. This is one concrete way to
implement the parent/child idea from [Subagents](index.md), not a general
requirement for subagents. ([Pi's pinned example README](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/README.md);
[extension source](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts).)

<!-- lesson-layer: plain -->

## One assignment, one separate process

Suppose Northstar asks a `scout` specialist to list only the requirements
stated in a saved job posting. The task tells the child which listing to
inspect; the extension does not automatically copy the parent's conversation
into the child's context. The child needs the listing text in its task or a
tool that can access it. The extension finds the selected agent's
configuration, then starts another `pi` process to do that work. The child has
its own context window. It sends messages back while it works, and the
extension returns the final result to the parent.

The profile is part of the assignment too. It can provide a role-specific
instruction and, optionally, a model or tool list. The extension chooses the
profile by name and combines it with the task the parent supplied. That means
the parent call is not simply “start another copy of myself”: the child can be
configured for a narrower role. The source does not mean the child receives
every piece of the parent's conversation history.

The repository's example README describes the child processes as having
isolated context windows, and its source launches a separate process for each
subagent invocation. That means the child has a separate conversation context;
it does **not** mean the child is isolated from the computer or protected by a
security sandbox. Its operating-system permissions still depend on how Pi and
the extension are run. ([Pi `v1.7.0` README](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/README.md);
[Pi security guidance](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/security.md).)

This example is useful because it makes the return path visible: parent tool
call, child work, messages back, then a tool result for the parent. The rest of
this reading follows that one path. The extension also supports batches and
chains, but those are not needed to understand a single delegation.

<!-- lesson-layer: advanced -->

## Follow the task into the child

The extension has two jobs before the process starts. It first resolves a
named agent profile. Pi's sample profiles are Markdown files with a name,
description, optional model or tool settings, and instructions. The extension
then builds the command-line arguments for the child. If the profile has
instructions, it writes them to a temporary file and passes that file to the
child; it appends the delegated task as the child's input. ([`resolveAgent`
and agent discovery in `agents.ts`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/agents.ts#L108-L147);
[`runSingleAgent` in `index.ts`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L340-L408).)

The child is started in JSON mode with session saving disabled. In plain terms,
the extension asks the child to report structured event lines and does not
reuse the parent's conversation session. These flags and the separate process
are Pi's design choices; another framework could keep the child inside the
same process, share some state, or transfer control another way. ([Pi
`runSingleAgent`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L365-L372).)

```mermaid
sequenceDiagram
    %% visual-id: pi-subagent-process-roundtrip
    accTitle: Pi's subagent extension sends work to a child process and returns its result
    accDescr: The parent Agent requests the subagent tool. The extension resolves a profile and starts a separate Pi process with the task. The child writes JSON events to standard output. The extension reads completed messages and emits progress updates to the parent. After the child process exits, the extension returns a tool result, and the parent checks its status and content before using it.
    participant Parent as Parent
    participant Extension as Extension
    participant Child as Child Pi
    Parent->>Extension: Call subagent
    Extension->>Extension: Resolve profile
    Extension->>Child: Start Pi (JSON)
    Child-->>Extension: JSON messages
    Extension-->>Parent: Progress
    Child-->>Extension: Process exits
    Extension-->>Parent: Tool result
    Parent->>Parent: Check status and content
```

Read the sequence from top to bottom: the parent calls the extension, the child
runs separately, and messages return as progress before the final tool result.
The parent checks the result before using it. The child writes JSON event lines to standard output. The extension parses
complete lines and keeps selected completed messages, including user,
assistant, and tool-result messages. As new messages arrive, it can emit a
partial update through Pi's extension API. That progress update and the final
tool result are different: an update says what the extension has seen so far;
the result arrives after the child run finishes. ([JSON event handling and
stdout listener](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L417-L449);
[process listeners](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L481-L505).)

The extension registers this capability as a tool, so the parent receives the
child's answer through the normal tool-result path in its own run. The child
does not take over the user-facing conversation in this example. That is why
the parent can compare the returned list with its own larger task before
deciding what to tell the user. ([Tool registration and `execute`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L572-L590);
[single-task result](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L802-L834).)

## Returning a result also means reporting failure

After the child exits, the extension records its exit code or termination
signal. It classifies the child as completed, failed, or aborted, and returns
the captured output as the tool result. The parent can then see a failure
instead of receiving an ordinary-looking answer when the child did not finish
successfully. ([Result classification](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L507-L528);
[tool result construction](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L802-L834).)

If the active subagent call is cancelled, the extension sends the child a termination signal; if
the process does not stop within 5 seconds, it sends a stronger kill
signal. It also removes the temporary prompt file during cleanup. These are
process-management details in this example, not behavior required of every
subagent system. ([Abort handling and cleanup](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L450-L466);
[temporary-file cleanup](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L529-L541).)

This is also why a caller should care about the status as well as the text.
The extension's result carries both captured messages and a status such as
`completed`, `failed`, or `aborted`. An answer that arrived before a crash is
not automatically a complete answer. Pi's example makes that distinction
available to the parent; the parent still has to decide whether a partial
result is useful or should be discarded.

The full extension is more than 1,000 lines because it also implements agent
discovery, parallel and chained modes, concurrency limits, progress display,
and result formatting. I have kept those details out of this trace so the
central handoff stays visible. This source reading does not claim that the
extension was run here, that the child result is correct, or that a separate
process is a security boundary.

The parent lesson's reusable idea is simpler than Pi's implementation: give a
child a bounded task, receive its work, and have the parent check how that work
is used. Pi `v1.7.0` shows one way to carry that out. ([Pi example README,
version `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/README.md).)

## References

- Pi, [Subagent example README at `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/README.md), checked 2026-12-02.
- Pi, [Subagent extension source at `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts), checked 2026-12-02.
- Pi, [Agent profile discovery source at `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/agents.ts), checked 2026-12-02.
- Pi, [Run Pi safely at `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/security.md), checked 2026-12-02.
