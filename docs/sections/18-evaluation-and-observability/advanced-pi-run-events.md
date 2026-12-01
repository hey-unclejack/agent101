# 18. (Optional) How Pi Makes Agent Runs Inspectable

*Uncle Jack's Agent Notes · Pi source commit `8a2fe6a6d6a86f1524079755e3698d012176e841` · checked 2026-12-02 · About 6 minutes*

**Pi can show the steps inside a run. Those steps do not tell me whether the task was done well.** That distinction is the useful part of this case study: Pi's event stream helps me inspect one attempt, while the success criteria from the main chapter are still needed to evaluate it.

<!-- lesson-layer: plain -->

## A final answer hides the path

Imagine Northstar Books asks its job-search Agent to find daytime, part-time design work in Taipei. The Agent searches for listings, reads the result, then gives a summary. If the summary leaves out an important constraint, the answer alone may not tell me where the problem began.

Pi's Agent Core exposes events as the run unfolds. In plain terms, a **run** is one attempt to handle a request. That run can contain more than one **turn**: the Agent asks the model, handles any requested tool work, then may ask the model again. A tool handoff does not necessarily end the run.

Think of the difference between watching one whole job-search attempt and looking at its individual steps. The run is the whole attempt. A turn is one stretch of model work and any related tool execution. An observer can use Pi's events to follow those boundaries and see when a tool starts and returns.

Suppose the Agent searches for listings, receives a result, and then asks the model to summarize it. I would expect to see the run begin, a turn start, tool activity, that turn end, another turn begin, and finally the run end. That order tells me the Agent did more than produce a single answer. It also gives me places to inspect if the summary seems to ignore the search result.

That helps answer “What happened during this attempt?” It does not answer “Did the Agent satisfy the request?” To judge that, I still need criteria such as “Do not describe a job's schedule as daytime unless the listing states it.” Pi's events can help investigate a result; they do not replace the evaluation described in the main article.

<!-- lesson-layer: advanced -->

## Pi makes the run visible in layers

I checked Pi's official `@earendil-works/pi-agent-core` documentation at commit [`8a2fe6a`](https://github.com/earendil-works/pi/commit/8a2fe6a6d6a86f1524079755e3698d012176e841) on 2026-12-02. Its `Agent` API lets an application subscribe to events. The README documents two useful sequences: a simple prompt and a prompt that leads to a tool call. The second sequence shows why one request can span several turns. These event names and details describe this Pi revision; they are not a universal Agent standard. ([Pi Agent Core README, “Event Flow”](https://github.com/earendil-works/pi/blob/8a2fe6a6d6a86f1524079755e3698d012176e841/packages/agent/README.md#event-flow).)

For this explanation, I group Pi's events around four parts of a run:

- **Whole run:** `agent_start` and `agent_end` mark one request attempt from beginning to end.
- **Turn:** `turn_start` and `turn_end` frame each model-and-tool turn.
- **Message:** `message_start` and `message_end` apply to user, assistant, and tool-result messages. `message_update` shows streaming assistant messages.
- **Tool execution:** `tool_execution_start`, `tool_execution_update`, and `tool_execution_end` show when a tool starts, reports progress, and finishes.

The diagram below condenses Pi's documented tool-call sequence. It is a source-based reconstruction, not a captured Northstar run. The model response requests a tool; Pi emits tool lifecycle events as it executes that call, adds the result to the conversation, and starts a follow-up turn in this documented example. The event subscriber receives these notifications while the run proceeds. The message events are useful for seeing when a message starts, streams, and ends; the tool events expose the separate execution interval. ([Pi Agent Core README, “With Tool Calls” and “Event Types”](https://github.com/earendil-works/pi/blob/8a2fe6a6d6a86f1524079755e3698d012176e841/packages/agent/README.md#with-tool-calls).)

The diagram follows one documented tool round-trip and a follow-up model response. It lists events emitted by Pi, rather than trying to draw every internal interaction with the model or tool. The user-message start and end events are included; repeated streaming updates are grouped as one event family.

```mermaid
sequenceDiagram
    %% visual-id: pi-run-event-sequence
    accTitle: Pi emits run and turn events for one tool round-trip
    accDescr: A user submits a prompt. Pi emits agent_start and turn_start, then message_start and message_end for the user message. After the assistant response that requests a tool, Pi emits assistant message events, tool_execution_start and tool_execution_end, and tool-result message start and end events. Pi emits turn_end, starts a second turn for the model's follow-up response, emits its assistant message events and turn_end, then ends the run with agent_end. Streaming update events may occur between message start and end.
    actor User
    participant Pi as Pi Agent
    participant Observer as Event subscriber
    User->>Pi: Submit one request
    Pi-->>Observer: agent_start
    Pi-->>Observer: turn_start
    Pi-->>Observer: message_start / message_end (user)
    Pi-->>Observer: message_start / update* / end (assistant tool call)
    Pi-->>Observer: tool_execution_start / update* / end
    Pi-->>Observer: message_start / message_end (tool result)
    Pi-->>Observer: turn_end
    Pi-->>Observer: turn_start
    Pi-->>Observer: message_start / update* / end (assistant answer)
    Pi-->>Observer: turn_end
    Pi-->>Observer: agent_end
```

There is one important gap between this event stream and a complete evaluation setup. The events tell me which parts of the run happened. They do not contain the job-search rule that says a schedule must come from the listing, and they do not decide whether the answer obeyed that rule. I need an evaluation case and its criteria for that judgment.

Pi's documented event stream also does not, by itself, promise that an external observer has saved a durable trace. An application may subscribe and inspect events, but persistence, redaction, access controls, and retention need their own design. The low-level `agentLoop()` API is described as preserving event order without waiting for asynchronous observers to finish before the producer continues; applications that need a stronger callback barrier should follow Pi's documented distinction between that API and the `Agent` class. ([Pi Agent Core README, “Low-Level API”](https://github.com/earendil-works/pi/blob/8a2fe6a6d6a86f1524079755e3698d012176e841/packages/agent/README.md#low-level-api).)

The lesson I carry from Pi is modest and useful: run and turn events can make the path easier to inspect. They are evidence about a particular attempt, not a verdict on success and not a complete production observability system. That is why Chapter 18 separates evaluation from observability, and Chapter 19 handles what it takes to operate a system over time.

## References

- Pi, [`@earendil-works/pi-agent-core` README: Event Flow, Event Types, and Low-Level API](https://github.com/earendil-works/pi/blob/8a2fe6a6d6a86f1524079755e3698d012176e841/packages/agent/README.md), pinned to commit `8a2fe6a6d6a86f1524079755e3698d012176e841`, checked 2026-12-02.
- Pi, [`agent-loop.ts`](https://github.com/earendil-works/pi/blob/8a2fe6a6d6a86f1524079755e3698d012176e841/packages/agent/src/agent-loop.ts), pinned to the same commit; consulted to confirm how the documented turn and run events surround continuation and tool results.
- Main lesson: [Evaluation and Observability](index.md).
