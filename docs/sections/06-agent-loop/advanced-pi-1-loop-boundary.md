# Agent Loop: Pi (1) — Reading Pi's Core Loop (Optional)

*Uncle Jack's Agent Notes · Updated 2026-11-30 · About 7 minutes*

A useful way to understand an agent loop is to follow one reply until the
program either has enough to stop or has a reason to ask the model again. In
Pi's `v1.7.0` source, that work is coordinated by `runLoop`: it receives the
model's response, may hand an operation to a separate executor, adds returned
results to the conversation context, and decides what happens next. ([Pi's
pinned `agent-loop.ts`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L172-L329))

<!-- lesson-layer: plain -->

## The result is what closes the circle

Imagine a customer asks a store's support assistant, “Can I return the kettle I
bought last week?” The assistant may need the order date before it can answer.
It asks another part of the system to look up the order. When that lookup comes
back, the assistant needs to see the result before it can give a useful answer.

That return trip is the part of an agent loop I used to overlook. The model's
request for an operation is not the answer. The program gets the operation's
result, puts it beside the conversation so the model can use it, and asks again
when more work is needed. If the reply is already a final answer, the program
can stop.

The customer-support example is an analogy, not a claim about Pi's product.
Pi's source follows the same broad pattern: receive a response, hand off any
requested operation, keep its result in context, then decide whether to
continue. A loop is useful when the answer depends on a new result or another step. A
one-shot question that needs no operation can end after the model replies. The
important point is not that every assistant needs a lookup; it is that a loop
must connect an action's result back to what the model sees next, and have a
condition for stopping.

<!-- lesson-layer: advanced -->

## Reading the loop in Pi

Pi `v1.7.0` puts the shared control flow in [`runLoop`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L172-L329). The public entry points prepare a new run or continue an existing one, then call this function. You do not need to know TypeScript to follow the structure below; the links let you inspect the real implementation.

The function has two loops. The **inner loop** handles model replies, delegated operations, and messages that should be considered before the next reply. The **outer loop** can start another round when follow-up messages arrive after the inner work would otherwise end. `hasMoreToolCalls` starts as true so the inner loop makes its first model request. ([source, lines 187–192](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L187-L192))

One flag in the second chart needs a little care. A **tool batch** means the
group of tool calls found in one assistant response. The executor returns a
`terminate` value for that group; `runLoop` sets `hasMoreToolCalls` to the
opposite value. So the flag tells the loop whether to continue, not whether a
tool call is still waiting to run. ([source, lines 267–281](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L267-L281))

The first chart follows a response through the core cycle. The second picks up
after `finishTurn` and shows what makes Pi ask again or end the run.

```mermaid
flowchart TD
    %% visual-id: pi-core-cycle
    accTitle: Pi v1.7.0 response and result cycle
    accDescr: Pi requests a model response. An error or abort ends the run. Otherwise, a response without tool calls proceeds directly to finishTurn. If there are tool calls, Pi checks whether the response hit the output length limit: potentially incomplete calls are rejected and turned into error results; other calls are delegated. Both paths add result messages to context before finishTurn.
    start([Request model response]) --> failed{Error or aborted?}
    failed -->|Yes| stop_error([End run])
    failed -->|No| tool_check{Tool calls?}
    tool_check -->|No| finish[Run finishTurn]
    tool_check -->|Yes| truncated{Hit output length limit?}
    truncated -->|Yes| reject[Reject calls and create error results]
    truncated -->|No| delegate[Execute delegated calls]
    reject --> append[Add result messages to context]
    delegate --> append
    append --> finish
```

The second chart follows the continuation decision after `finishTurn`:

```mermaid
flowchart TD
    %% visual-id: pi-loop-continuation
    accTitle: Pi v1.7.0 continuation and stop conditions
    accDescr: After finishTurn, Pi ends immediately if the decision says end. Otherwise, it checks whether the inner loop should continue because the tool batch did not request termination or steering messages are pending. If not, it checks for queued follow-up messages, then an explicit continuation request. Either continuation path starts another outer round and leads to a model request. With none of these conditions, Pi emits agent_end and ends.
    start([After finishTurn]) --> end_decision{Did finishTurn choose end?}
    end_decision -->|Yes| stop_end([Emit agent_end])
    end_decision -->|No| inner_check{Continue inner loop?
Batch continues or messages pending}
    inner_check -->|Yes| next_request([Request next response])
    inner_check -->|No| followup_check{Follow-up messages queued?}
    followup_check -->|Yes| outer_round[Start outer round]
    followup_check -->|No| continuation{Explicit continuation requested?}
    continuation -->|Yes| outer_round
    continuation -->|No| stop_natural([Emit agent_end])
    outer_round --> next_request
```

Read each diamond as a question the program actually checks. The rectangles
are work it performs. In particular, the model does not itself decide whether
the program has permission to run a tool: these diagrams show the loop's
control flow only. Chapter 7 covers what tools are and how their execution
should be designed.

When the response contains a tool call, `runLoop` checks the stop reason. If
the model hit its output length limit, Pi treats the arguments as potentially
incomplete, skips execution, and creates error results. Otherwise, it passes
the calls to `executeToolCalls`; this article treats that helper as a black
box. Either way, `runLoop` appends the result messages to
`currentContext.messages`. That update is the hinge in the cycle: on the next
trip through the inner loop, Pi can prepare another request using context that
now includes the results.
([source, lines 267–295](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L267-L295))

A response can end before reaching tool handling. If its stop reason is `error`
or `aborted`, Pi calls `finishTurn`, emits the end events, and returns. This
early exit is separate from the length-limit check for tool calls.
([source, lines 250–265](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L250-L265))

After handling the response, Pi calls `finishTurn`. A configured decision may
end the run. Otherwise, the loop checks whether the tool batch requested
continuation or steering messages are pending; after the inner loop has no
more immediate work, it checks for
follow-up messages and an explicit continuation. If none applies, it emits
`agent_end`. These are Pi-specific hooks and branches, not a checklist every
agent must copy. ([source, lines 289–329](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L289-L329))

This is the useful reading habit: after each model response, ask **what new
information enters the context, and which condition sends control around
again?** That question reveals the loop without requiring us to read all 952
lines in one sitting. Pi's streaming events and the exact timing of queued
messages add another layer; I leave those for the next Pi companion reading. Tool design and execution belong to Chapter 7, “Tool Use.”

I checked Pi `v1.7.0`, released on 2026-11-27; the [official releases
page](https://github.com/earendil-works/pi/releases) listed it as the latest
release on 2026-11-30. The control flow above describes that tagged version.
Other agents may organize their loop differently.

## References

- Pi, [`agent-loop.ts` at v1.7.0](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts), especially `runLoop` and `streamAssistantResponse`; checked 2026-11-30.
- Pi, [How Pi Works at v1.7.0](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/how-pi-works.md); checked 2026-11-30.
- Pi, [official releases](https://github.com/earendil-works/pi/releases); checked 2026-11-30.
