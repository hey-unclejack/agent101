# Subagents

*Uncle Jack's Agent Notes · Updated 2026-12-02 · About 7 minutes*

**Giving an Agent more workers does not make it responsible for less.** A
subagent can take one focused piece of a larger task, but the parent Agent
still has to decide what to delegate and whether the returned work is useful.

<!-- lesson-layer: plain -->

## Ask for one useful piece

Northstar Books is helping me prepare an application for a job I saved. The
listing is long. Northstar could read it, compare it with my experience, and
draft an application in one run. Or it could ask a specialist Agent to extract
the requirements stated in the listing, then use that short result while
preparing the draft.

That second Agent is a **subagent**: an Agent asked by another Agent to handle
part of a larger task. The first Agent is the **parent**. It gives the child a
task, and later receives the child's work. Northstar might ask: “Read this job
listing. List only requirements the employer explicitly states. Include the
wording that supports each one; mark anything unclear as unknown.”

The request has a boundary and a deliverable. It gives the child enough
information to do one job, while leaving the larger application with Northstar.
The subagent can focus on the listing. Northstar still needs to check the
extracted requirements against the source before using them. A subagent's
answer is another Agent's output, not independent proof.

The parent should not assume the child sees everything from the original
conversation. Some systems give a child its own context; others pass along part
of the parent's history or share state in a different way. The task should
include the source, relevant facts, and limits the child actually needs. “Use
only the saved listing” is a useful boundary if Northstar wants facts from the
employer rather than guesses based on my preferences.

```mermaid
flowchart TD
    %% visual-id: subagent-delegation-return
    accTitle: A parent Agent delegates and checks a subtask
    accDescr: The parent defines a bounded subtask and passes relevant context to the child Agent. The child does the requested work and returns a result. The parent checks that result and then uses supported findings in the larger task.
    A[Parent defines a bounded subtask] --> B[Pass task and relevant context]
    B --> C[Child Agent does the subtask]
    C --> D[Return result to the parent]
    D --> E[Parent checks the result]
    E --> F[Use supported findings in the larger task]
```

The flow goes from the parent to the child and back. In this example, the child
does not submit an application or decide what I should claim. Northstar checks
the returned notes against the posting, combines them with information I have
actually provided, and remains responsible for the draft.

## When a second Agent helps

A subagent is useful when a larger job contains a piece that can be handled
with a clear assignment and returned in a useful form. For example, one worker
could extract the requirements from a listing while Northstar gathers the
experience I have already shared. If neither task depends on the other's
result, a system may run them at the same time. They still need a parent to
combine their findings.

Not every extra Agent makes the work better. Delegation adds another model
task. It may take more time, use more tokens, and create more results to check.
Two children may repeat work or return findings that do not fit together. A
child may also lack context the parent assumed was obvious. If a task is small,
linear, or depends on details that are hard to summarize, keeping it with one
Agent may be simpler.

There is also a difference between a child Agent and an ordinary tool. A tool
usually performs a defined operation, such as looking up a saved job listing.
A subagent is another model-led task: it can interpret the assignment and may
use its own available tools while doing it. A system still has to decide which
instructions and capabilities the child receives. Giving a child more
capabilities does not automatically make it better for the task.

Parallel work is useful only when the pieces can proceed independently. If
Northstar needs to know which employer is hiring before it can search for that
employer's application form, the second task depends on the first. It should
wait for the first result, or the parent should explicitly coordinate the
sequence. Otherwise the children may search using guesses or duplicate work.

The useful question is not “Can I add another Agent?” It is “Can I describe a
piece of this task clearly, give the worker the information it needs, and make
good use of the result it returns?”

<!-- lesson-layer: advanced -->

## Two ways a specialist can participate

Implementations differ in what happens after a specialist finishes. In the
OpenAI Agents SDK, one pattern treats a specialist Agent like a tool: the
manager calls it for a bounded subtask, receives its result, and stays in
control of the conversation. Another pattern, called a **handoff**, transfers
the active conversation to a specialist so it can answer the user directly.
Those are SDK-specific names for two different control choices, not rules that
every Agent system must follow. ([OpenAI Agents SDK, “Agent orchestration,”
checked 2026-12-02](https://openai.github.io/openai-agents-python/multi_agent/).)

For Northstar's requirement-extraction task, the manager should keep control:
the extracted list is one input to a larger application, not the finished
answer. If a specialist instead needs to become the user's direct contact for
the rest of a conversation, a handoff may fit better. The parent-child
relationship alone does not determine which interaction an implementation
uses.

This distinction matters when deciding what to delegate. If the parent needs
to compare several returned results, it should remain in control long enough
to do that synthesis. If the next specialist should own the response and the
previous Agent no longer needs to combine other work, transferring the
conversation can be simpler. A framework may expose one or both patterns, and
the exact state each specialist receives depends on that framework's
configuration.

Anthropic describes an **orchestrator-workers** pattern in which a central
model breaks a task into subtasks, delegates them, and synthesizes their
results. This is a useful comparison for the Northstar example, though the
article describes a pattern rather than a formal standard. ([Anthropic,
“Building effective AI agents,” checked 2026-12-02](https://www.anthropic.com/research/building-effective-agents).)

I keep this note for designing a delegation: **name the child's deliverable,
include the context and limits it needs, and keep a parent responsible for
checking how the result is used.** A subagent can divide the work. It cannot
take away the need to understand the whole task.

## References

- Anthropic, [Building effective AI agents](https://www.anthropic.com/research/building-effective-agents), “Workflow: Orchestrator-workers”; checked 2026-12-02.
- OpenAI Agents SDK, [Agent orchestration](https://openai.github.io/openai-agents-python/multi_agent/); checked 2026-12-02.
