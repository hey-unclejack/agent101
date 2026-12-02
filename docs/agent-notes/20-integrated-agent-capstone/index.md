# 20. Integrated Agent Capstone

*Uncle Jack's Agent Notes · Sources checked 2026-12-02 · About 8 minutes*

**A good capstone does not use every pattern in the course. It gives each job
to the part of the system that can handle it safely.** I use one familiar task
to see how those choices fit together.

<!-- lesson-layer: plain -->

## One useful job, with a clear stopping point

Northstar Books wants a small assistant to help someone look for part-time work
in Taipei. One listing names its schedule. Another does not. The assistant can
search the listings and explain what they say, but it should not invent the
missing detail or apply for a job on the reader's behalf.

That boundary gives me a better starting point than “add an Agent.” I ask what
the reader needs, which information is available, and which decision should
stay with the person looking for work.

For this capstone, the model can choose how to search and summarize the records
it receives. A small application connects it to one search tool that reads a
local sample catalog. In a live run, the application sends what you type and
the matching fictional listings to OpenAI. The catalog and shortlist are
stored on your computer. The ID you select for saving and your confirmation
stay in the application. Use a sample request without personal details.

After the search, the application shows the returned listing IDs. The reader
chooses an ID, and the application asks once more before adding it to the
shortlist. The model receives one read-only tool.

That final step is deliberately ordinary. If the reader presses Enter or says
no, nothing is saved. If they choose an ID that was not in the displayed
results, the application rejects it. Only a known listing and a clear yes can
change the shortlist.

## A small design is a real design choice

I could add memory, multiple agents, or a connection to a job-board service.
Each would introduce another moving part without helping this narrow request.
The search can use local sample records, the user only needs this one result,
and there is no need to ask another Agent to do a separate piece of work.

The same reasoning applies to Skills and MCP. Reusable instructions would help
if the assistant needed a repeated procedure across tasks. An MCP connection
would help if it needed to reach a separate service. Neither is required to
search three local examples. Chapter 19 covers what changes when a prototype
becomes a deployed service. In this capstone the terminal program runs on your
computer and uses a hosted model.

The useful integration is smaller: one model loop, one read-only tool, one
application-owned check before a local write, and tests for both the allowed
and rejected paths. The goal is not to show off a collection of components. It
is to make the system's boundaries easy to explain.

## What the reader still controls

There is a difference between a model suggesting a next step and the program
being allowed to perform it. Here the model can ask the application to search.
The program performs that search because it has registered the tool. The model
cannot ask the program to save a listing. The reader must choose a result and
confirm the local change.

This is useful when a system can prepare information but should leave a
meaningful decision with a person. It is only a small local demonstration: the
terminal prompt is not a secure approval system for a team or a public service.
The listings are fictional and do not come from a real job board. An answer
from a live model can still be wrong, so the reader should compare it with the
displayed record before relying on it.

The course's reusable lesson is simple: start with the user's goal, give the
model only the capability it needs, keep validation and side effects in the
application, and test the boundary. Everything else can wait until the task
gives you a reason to add it.

<!-- lesson-layer: advanced -->

## Follow the boundary through the program

The application has two paths. The first lets the Agent read matching local
records. The second begins after the Agent has returned: the reader selects a
displayed ID, the program validates it, and a separate confirmation gates the
write. The model cannot skip ahead to that write.

<div class="agent101-flow-comparison" markdown="1">

<div class="agent101-flow-panel" markdown="1">

#### The search loop

```mermaid
flowchart TD
    %% visual-id: capstone-job-search-loop
    accTitle: Agent search loop for the job request
    accDescr: The reader enters a job request. The first model request must use the only available tool. The application checks the search arguments, reads matching local sample records, and returns them to the model. The model can ask for another search or return a final answer.
    Start([Reader enters job request]) --> Ask[Require search on first model request]
    Ask --> Validate[Validate search arguments]
    Validate --> Search[Search local sample records]
    Search --> Return[Return records to model]
    Return --> More{Does the follow-up request another search?}
    More -- Yes --> Validate
    More -- No --> Answer([Show final answer])
```

</div>

<div class="agent101-flow-panel" markdown="1">

#### The optional save

```mermaid
flowchart TD
    %% visual-id: capstone-shortlist-approval
    accTitle: Reader-controlled shortlist save after the Agent answers
    accDescr: After the final answer, the reader may skip saving, enter an ID that was not returned and be rejected, or choose a returned ID. The application asks for confirmation before writing. A declined confirmation makes no change; only a valid ID and a clear yes reach the local shortlist write.
    Answer([Final answer shown]) --> Choose{Does the reader enter an ID to save?}
    Choose -- No, skip --> Skip([Shortlist unchanged])
    Choose -- Yes --> Valid{Is the ID in the returned results?}
    Valid -- No --> Reject([Reject ID; do not write])
    Valid -- Yes --> Confirm{Does the reader confirm the save?}
    Confirm -- No --> Skip
    Confirm -- Yes --> Write[Add ID to local shortlist]
    Write --> Saved([Shortlist updated])
```

</div>

</div>

The return arrow is the Agent loop: after each search result comes back, the
model can request another search or produce its answer. The first search is
required because the program sets `tool_choice` to `required` while only
`search_jobs` is available. The two later decisions belong to the reader and
application. They are not the model making an unchecked write.

## Build it in small pieces

This example builds on the loop in Chapter 6 with a catalog search on your
computer and model requests through the OpenAI Responses API. The model
receives one strict function schema, a description of the permitted inputs.
[OpenAI tools guide](https://developers.openai.com/api/docs/guides/tools).

First, the application defines what data exists and what search request it
will accept. The schedule may be absent, so the local record keeps that value
as `None` instead of filling it in.

```python
--8<-- "agent-notes/20-integrated-agent-capstone/example/capstone.py:catalog-and-tool"
```

Notice the model has no `save_shortlist` tool. Once it returns an answer, the
application asks the reader to select a result. The function below checks that
the ID really appeared in the search and asks for confirmation before opening
the local file for writing.

```python
--8<-- "agent-notes/20-integrated-agent-capstone/example/capstone.py:approval-gate"
```

The loop itself does not know what a job listing is. It receives a model
request, passes the registered search call to the application, sends the
result back, and stops at a final answer or a small request limit. The
provider adapter, a small function that translates between the loop's internal
format and the provider API format, connects those steps to the Responses API.

```python
--8<-- "agent-notes/20-integrated-agent-capstone/example/capstone.py:agent-loop"
```

Suppose you enter “Find part-time jobs in Taipei” and the model asks to search
for location `"Taipei"` and job type `"part-time"`. Here is what crosses the
API boundary on that path.

| Model request | What the application sends to OpenAI |
| --- | --- |
| Initial request | The text you entered in `input`, the model name, the example's instructions, and the `search_jobs` schema. The request requires a tool call and disables parallel tool calls. |
| Request after the local search | The prior response ID, model name, instructions, and tool schema, with parallel tool calls disabled again. The `input` is now a `function_call_output` item. It carries the tool call ID and an `output` string containing the matching listings as JSON. Each listing includes `id`, `title`, `company`, `location`, `job_type`, and `schedule`. For these filters the matches are NS-101 and HW-207. HW-207 has a `null` schedule. |

On this path, a final answer takes two model requests. Another search adds a
request, up to the loop's limit of four. The shortlist prompt runs afterward
and handles the selected ID and confirmation locally.

The complete program connects the search, loop, and post-run approval prompt.
Use [`capstone.py`](example/capstone.py) and
[`requirements.txt`](example/requirements.txt) with the
[setup and verification instructions](example/README.md).

??? note "Complete runnable program"

    ```python
    --8<-- "agent-notes/20-integrated-agent-capstone/example/capstone.py:complete-program"
    ```

## What do the checks prove?

The tests use prepared model turns, so they run without an API key or network.
They check that a search result returns to the next model turn; that the
application rejects unknown tools, extra search arguments, and IDs that were
not shown; and that declining approval leaves the shortlist unchanged. The
approval test writes to a temporary directory. A fake API client also checks
the exact two requests in the example above.

Those tests establish the behavior of the application code under the cases
they cover. They do not establish that a live model will always pick the right
search, summarize every listing accurately, or find actual current openings.
For that, I would add representative live-model cases and inspect a trace when
a run surprises me. OpenAI's current guidance similarly separates repeatable
checks of answers and actions from traces used to investigate individual runs
([Evaluate agent workflows](https://developers.openai.com/api/docs/guides/agent-evals)).
This capstone keeps its verification local rather than adding a production
trace recorder.

The [example README](example/README.md) lists the Python version, setup,
environment variable, commands, expected behavior, and limitations. A live
request can incur API charges. The catalog remains fictional even when the
model call is real.

## References

- OpenAI, [Agents SDK Quickstart](https://developers.openai.com/api/docs/guides/agents/quickstart), checked 2026-12-02.
- OpenAI, [Using tools](https://developers.openai.com/api/docs/guides/tools), checked 2026-12-02.
- OpenAI, [Guardrails and human review](https://developers.openai.com/api/docs/guides/agents/guardrails-approvals), checked 2026-12-02.
- OpenAI, [Evaluate agent workflows](https://developers.openai.com/api/docs/guides/agent-evals), checked 2026-12-02.
- OpenAI, [GPT-5.4 mini model](https://developers.openai.com/api/docs/models/gpt-5.4-mini), checked 2026-12-02.
