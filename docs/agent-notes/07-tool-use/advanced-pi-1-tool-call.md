# 07. (Optional) Following One Pi Tool Call

*Uncle Jack's Agent Notes · Updated 2026-12-01 · About 7 minutes*

In the Tool Use chapter, the model asks for a named task and the application
connects that name to work it can run. I wanted to see what sits between that
request and the work itself. Pi is a useful case to inspect because its agent
package keeps those steps visible in the source.

This is an optional source reading of Pi `v1.7.0`, checked on 2026-12-01. The
tagged release was listed as the latest Pi release on that date, but the code
below is still a snapshot of that version, not a rule for every agent.
([Pi releases](https://github.com/earendil-works/pi/releases).)

<!-- lesson-layer: plain -->

## A request is only the beginning

Imagine the Northstar Books assistant from the Tool Use chapter receives this
request:
“When does the Customer Support Associate role close?” The model could ask
for a tool named `get_application_deadline` and provide the job title. That sentence
describes our course example; Pi does not come with this job-search tool.

Even when a model names a tool, the application still has work to do. It has
to find a matching tool, check what the model supplied, run the matching
operation, and report what happened. If the name is unknown or the supplied
details do not fit, the operation should not quietly run anyway.

In Pi, an individual tool has a definition and an `execute` function. The
definition gives the agent a named capability and the shape of its inputs.
The `execute` function is the part that performs the operation. Pi places
preparation and checks between the request and that function. In some
configurations, a hook can also stop the call before execution. A hook is an
optional checkpoint supplied by the surrounding application.

For example, a successful path finds the matching tool, accepts the checked
job title, runs the lookup, and returns a deadline. If the tool name is
misspelled, the application can return an error before searching anything.
Seeing both paths helps separate the model's request from the program's work.

The useful distinction is simple: **a model's tool request is a proposal to
perform work; the program decides whether that request matches something it
can run, and then reports the outcome.** A request is not proof that work
already happened.

This view is useful when you are tracing a wrong result or deciding where an
application should inspect a tool request. It also has limits. Pi's checks
describe this version's execution path; they do not by themselves tell us
whether an operation is appropriate, whether a person authorized it, or
whether its data is reliable. Those are separate design questions.

<!-- lesson-layer: advanced -->

## From request to result

Pi's `agent-loop.ts` offers a focused way to follow one call. The agent loop
uses helper functions to prepare, execute, and finish calls. The exported
[`runToolCall`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L814-L822)
wraps the same stages for a direct one-call invocation; it does not itself
emit loop events or add a result message. In the normal agent loop, the
sequential and parallel batch helpers call the preparation and execution
helpers, then create tool-result messages. The article below follows the
shared lifecycle of one call and leaves batch policy aside.

| Stage | What Pi does | What can happen before the tool runs |
| --- | --- | --- |
| Find | [`prepareToolCall`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L708-L779) searches the available tools for one whose name matches the request. | If no tool has that name, Pi creates an error result. |
| Prepare and check | [`prepareToolCallArguments`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L694-L706) can adapt the arguments; Pi then validates them against the tool's schema. | If preparation or validation fails, Pi returns an error result without invoking `execute`. |
| Optional checkpoint | If configured, `beforeToolCall` receives the request, checked arguments, and context. | A hook can block the call, in which case Pi makes an error result and skips execution. |
| Execute | [`executePreparedToolCall`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L824-L860) invokes the matched tool's `execute` function with its call ID and checked arguments. | If execution throws, Pi catches the error and turns it into an error result. |
| Finish | [`finalizeExecutedToolCall`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L862-L913) can apply an optional `afterToolCall` hook and returns the final outcome. The loop then builds a [`toolResult` message](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L933-L947). | The returned result carries an error flag when the operation or a hook failed. |

The table points to a key boundary: **validation checks whether the provided
arguments fit the tool's declared input shape. It does not decide whether the
requested action is allowed.** Pi offers hooks where surrounding code can
intervene, but a hook is only one mechanism. The later Permissions and
Guardrails chapter covers those policies as a design topic.

The error path is not an afterthought. Pi's source documents that unknown
tools, validation errors, blocked calls, aborted calls, and thrown errors are
represented as outcomes with `isError: true`. That lets the surrounding loop
record a result for the call, even when the handler never ran. An error result
and a successful result are both information the rest of the system may need;
they should not be confused with one another.

There is a second boundary worth keeping in view. In the main loop, Pi can
receive several tool calls in one model response. It has separate logic for
processing those calls sequentially or in parallel. This article deliberately
stops at one call, so it does not explain those batch rules or the events
emitted around them. Those are separate questions from what happens inside
one call.

The general lesson is not that every agent must copy Pi's function names or
hook system. It is that tool execution has distinct stages. When reviewing an
agent, ask: where is the requested name resolved, where are inputs checked,
where does the operation actually run, and how does success or failure return
to the loop?

## References

- Pi, [`agent-loop.ts` at `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts), checked 2026-12-01.
- Pi, [`types.ts` at `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/types.ts), checked 2026-12-01.
- Pi, [releases](https://github.com/earendil-works/pi/releases), checked 2026-12-01.
