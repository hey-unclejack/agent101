# Advanced: How Pi Handles Tool Call Batches (Optional)

*Uncle Jack's Agent Notes · Updated 2026-12-01 · About 7 minutes*

In the last Pi reading, I followed one tool call from its name to its result.
Now imagine the Northstar Books assistant needs two facts about the same role:
its application deadline and its location. Could it look up both at once?

This is a source-guided reading of Pi `v1.7.0`, checked on 2026-12-01. The
release page listed that version as latest on the check date. The exact policy
below is still one version's implementation, not a requirement for every
agent. ([Pi releases](https://github.com/earendil-works/pi/releases).)

<!-- lesson-layer: plain -->

## Two requests, one reply

An assistant can ask for more than one tool operation in a single reply. For
example, it might request the deadline lookup and the location lookup for
Northstar Books' Customer Support Associate role. We can treat those as two
independent reads from the saved job record. This is the course's fictional
example; Pi does not include a job-search assistant or these two tools.

The application can handle the requests one at a time. It looks up the
deadline, waits for that result, then looks up the location. Or it can start
both lookups without waiting for the first to finish. This overlap is called
**parallel execution**. It can help when tasks are independent, because one
does not need the other's answer before it can begin.

The important point is that “parallel” describes when operations run. It does
not mean the system has discovered that they are independent. If one operation
needs the result of another, the application should not treat them as a safe
pair just because they arrived together. A model's batch is a group of
requests, not proof that their order does not matter.

There is another detail that can surprise people: the order in which work
finishes does not have to become the order in which results are shown to the
model. If the location lookup finishes first but the model asked for the
deadline first, the application can still return the deadline result first.
The results remain understandable in the order of the original requests.

So batching involves three separate choices: which tasks belong together,
whether they run one by one or overlap, and how their results are returned.
Running work concurrently can reduce waiting, but it can also make failures
and progress harder to reason about. Use it when the operations are
independent and the application can handle their results safely.

<!-- lesson-layer: advanced -->

## Pi chooses a path for the whole batch

In Pi's agent loop, a **batch** is the set of tool calls found in one assistant
message. The selector in
[`executeToolCalls`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L518-L533)
chooses how that set will be processed. The configuration type documents
`parallel` as the default. The selector switches to the sequential helper if
the global setting is `sequential` **or if any requested tool is marked
sequential**. Otherwise, the batch uses the parallel helper.
([`AgentLoopConfig` and `ToolExecutionMode`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/types.ts#L39-L47),
[mode configuration](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/types.ts#L284-L317).)

That per-tool rule applies to the **whole batch**. If the assistant requests
three tools and one of them has `executionMode: "sequential"`, Pi processes
all three sequentially. The setting is not a way to run just that one tool
alone while the other two run concurrently. It gives the application a
straightforward guarantee: one tool can require an ordered batch path.

| Part of the path | Sequential mode | Parallel mode |
| --- | --- | --- |
| Before execution | Prepare a call, then continue with that call. | Prepare each call one by one in the assistant's order. |
| Running the tool | Finish the current call before starting the next. | After preparation, start the allowed execution tasks together. |
| Returning results | Emit each result before moving to the next call. | Wait for the execution tasks, then emit result messages in the assistant's original order. |

Pi's [`executeToolCallsSequential`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L540-L590)
implements the left column: each loop iteration prepares, executes, finalizes,
and returns one tool result before starting the following call. If a call
fails preparation, that call gets an error result and the loop still proceeds
to the next item in the batch.

The parallel path has two phases that are easy to miss. First,
[`executeToolCallsParallel`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L592-L660)
walks through the calls in order and prepares them. A call that cannot be
prepared is recorded as an error outcome; it does not prevent the other calls
from being prepared. Then Pi invokes the prepared operations through
`Promise.all`, which lets the eligible work run concurrently.

An execution error is also kept with its own call. Pi's
[`executePreparedToolCall`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L824-L860)
catches a thrown tool error and turns it into that call's error outcome; the
failure alone does not reject the batch or automatically cancel its other
operations. A shared abort signal is a separate cancellation path.

Pi waits for that group of operations to settle before it creates and emits
the batch's tool-result messages. The messages are then built by walking the
ordered outcomes, so they follow the order of the calls in the assistant's
reply. A fast lookup may finish before a slow one, but its result message can
still appear after the earlier request's message. This separates execution
completion from the order presented back to the model.

Pi also records tool-execution end events as each operation completes; its
type documentation distinguishes that completion order from the later
assistant-order result messages. The detailed event stream belongs with the
Pi agent-loop companion, so I am keeping the distinction here brief.

The source shows that Pi does not infer dependencies between requested tools.
The batch selector checks settings and tool modes; it does not inspect what a
tool's output means to another tool. For a real application, asking for both a
job's deadline and its location is a reasonable parallel pair if each lookup
reads the same saved record independently. “Find a matching job, then look up
its deadline” is different: the second action depends on the first result and
should be represented as a later step.

This is the reusable lesson: a batch is a scheduling choice, not a guarantee
of independence. Pi's implementation makes one policy explicit: prepare calls
in order, then overlap allowed work; meanwhile keep result messages in the
order the assistant requested them. Another agent may choose different
defaults or result ordering, so check those details rather than assuming them.

## References

- Pi, [`agent-loop.ts` at `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts), checked 2026-12-01.
- Pi, [`types.ts` at `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/types.ts), checked 2026-12-01.
- Pi, [releases](https://github.com/earendil-works/pi/releases), checked 2026-12-01.
