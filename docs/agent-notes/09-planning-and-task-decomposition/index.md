# Planning and Task Decomposition

*Uncle Jack's Agent Notes · Updated 2026-12-01 · About 8 minutes*

A task list does not do the work. It makes the work easier to see, update, and check. That distinction changed how I think about planning in an Agent: the plan needs a place to live, but it must stay separate from the tools that carry out its steps.

<!-- lesson-layer: plain -->

## One request, several steps

Let's continue with the Northstar Books job-search assistant. Imagine I ask it to compare a saved Customer Support Associate listing with my preferences—Taipei or remote, preferably daytime—and draft a short application note. I add one constraint: do not send it.

The fictional posting is in Taipei and asks for at least 1 year of customer-service experience. My request says I have 3 years in customer support. Those details appear to fit. But the listing says nothing about working hours, so the assistant cannot tell me whether the job is daytime.

A useful plan makes that gap visible before the assistant writes. Here is the plan after it reads the listing:

<!-- visual-id: job-search-plan-fields -->
| Task and what it needs | Done when… | Status after lookup |
|---|---|---|
| Read the listing and request | The location, experience requirement, and missing details are recorded. | Completed |
| Compare confirmed criteria (needs the listing and request) | Each criterion is marked as a match, mismatch, or unknown, with its source. | In progress |
| Draft a short application note (needs the comparison) | It uses confirmed facts and stays a draft. | Pending |
| Check the draft (needs the draft and original request) | Its claims are supported, and it has not been sent. | Pending |

The table is more than a reminder to “do the job search.” It shows what the next action needs and what evidence would make it complete. Since the posting has no schedule, the assistant can mark schedule fit as unknown and continue with the parts it can verify. It should not quietly turn “daytime preferred” into “this job is daytime.”

This plan changes what the assistant does next, but it does not do any of those steps. Another tool reads the saved listing. The model compares the result and drafts the note. The plan is a visible record of the work, not a substitute for the work.

## Not every request needs a checklist

If I ask only for the deadline of one saved job, a direct lookup is enough. A plan would add overhead without helping me understand the result. Planning is useful when a request depends on several actions or facts, especially when a later step depends on an earlier result.

I also would not treat a checked box as proof. “Read the listing” is complete only when the listing was actually returned. “Check the draft” is complete only when its claims have been compared with the available facts. A model can update a task list incorrectly, so the result still needs evidence.

The boundary matters here too: my request was to prepare a draft, not submit an application. Adding steps to a plan does not give the assistant more authority. The permission check from Chapter 8 still applies to a consequential action.

<!-- lesson-layer: advanced -->

## Give the plan a place to live

The harness—the application code that coordinates model requests, tool calls, and returned results—can expose a planning tool such as `todo_write`. The model can use it to create or replace a list of tasks and statuses. A different tool handles a job lookup. Their names may sit in the same tool menu, but their responsibilities are different: `todo_write` changes planning state; `search_saved_job` returns job information.

The sequence below follows the Northstar example. The first tool call records the plan. The lookup tool returns a posting with no hours listed. The model then updates the plan before drafting. The application note is still a draft; no submission occurs.

```mermaid
sequenceDiagram
    %% visual-id: planning-tool-and-action-tool
    accTitle: A planning tool and a job-search tool do different work
    accDescr: A person asks an Agent to compare a saved job and prepare an unsent draft. The model asks the application to store an initial plan through todo_write. The application updates its in-memory plan and returns the state to the model. The model separately requests a saved-job lookup. The application reads the listing and returns that work hours are not listed. The model sends a revised plan through todo_write. The application returns the revised state to the model before it drafts a note. The Agent returns the draft and reports the unknown schedule. It does not submit the application.
    actor Person
    participant Agent as Agent application
    participant Model
    participant Plan as In-memory plan
    participant Jobs as Saved jobs
    Person->>Agent: Compare the listing and draft a note without sending
    Agent->>Model: Request a response with available tools
    Model->>Agent: todo_write(initial task list)
    Agent->>Plan: Validate and replace task state
    Plan-->>Agent: Current tasks and statuses
    Agent-->>Model: Plan tool result
    Model->>Agent: search_saved_job(title)
    Agent->>Jobs: Read the saved listing
    Jobs-->>Agent: Taipei, schedule not listed
    Agent-->>Model: Lookup result
    Model->>Agent: todo_write(revised task list)
    Agent->>Plan: Validate and replace task state
    Plan-->>Agent: Updated tasks and statuses
    Agent-->>Model: Revised plan tool result
    Model-->>Agent: Draft note, schedule fit is unknown
    Agent-->>Person: Return the draft without submitting
```

The plan handler does not search, compare, or draft. It accepts the list and returns the current state to the model. A task marked `completed` still needs a real result behind it; the list alone cannot verify that result.

## Build the new responsibility in small pieces

The local example focuses on what Chapter 9 adds. It uses prepared tool requests so the result is repeatable and needs no API key. The code really validates, stores, and renders task state. The prepared requests stand in for what a model might send; they do not show whether a live model would make a good plan.

First, the application needs a place to keep the current plan. This manager validates the whole replacement before changing the current state. If the proposed list is malformed, the previous plan remains available.

```python
--8<-- "agent-notes/09-planning-and-task-decomposition/example/todo_write.py:task-state"
```

For this sequential example, the manager allows at most one task to be `in_progress`. That is a design choice, not a rule for every Agent; a system that can safely do independent work in parallel may need different states.

Next, the application exposes a small handler for plan updates. It receives the proposed list, asks the manager to validate it, and returns the rendered state.

```python
--8<-- "agent-notes/09-planning-and-task-decomposition/example/todo_write.py:todo-write-handler"
```

The handler is registered beside the saved-job lookup. This makes the separation visible in the code: one tool changes the task list, while the other reads a job record. Dispatch just selects the requested handler and returns its result.

Here is the scenario-specific lookup function. It reads the Northstar fixture; it does not update the plan. Keeping this small adapter separate makes the reusable task manager easier to recognize.

```python
--8<-- "agent-notes/09-planning-and-task-decomposition/example/todo_write.py:job-search-handler"
```

```python
--8<-- "agent-notes/09-planning-and-task-decomposition/example/todo_write.py:plan-tool-dispatch"
```

The demo sends a prepared initial plan, looks up the listing through the separate action handler, then sends a revised plan that marks the missing schedule as unknown. It demonstrates a real local state update, not a live Agent run.

```python
--8<-- "agent-notes/09-planning-and-task-decomposition/example/todo_write.py:plan-update-demo"
```

This resembles one implementation in [shareAI-lab's `s05_todo_write`](https://github.com/shareAI-lab/learn-claude-code/blob/448c75bb596917ad196cc1fb7558f459c5c50fdd/s05_todo_write/README.md): its `todo_write` handler updates and returns task state, while other tools perform the requested work. Its implementation also limits the list to 20 items, permits one active item, and adds a reminder after 3 consecutive tool-use rounds without a `todo_write` call. Those are choices in that version of the harness, not general rules for Agents. The chapter borrows the separation between planning and execution, not its coding-agent tools or full harness. [The source code](https://github.com/shareAI-lab/learn-claude-code/blob/448c75bb596917ad196cc1fb7558f459c5c50fdd/s05_todo_write/code.py) is pinned to commit `448c75bb596917ad196cc1fb7558f459c5c50fdd`, checked 2026-12-01.

Our example keeps only the responsibility this chapter needs. It does not call a model, does not enforce dependencies or completion evidence, and keeps the plan in memory. The table explains what makes a plan actionable; the code shows how an application can store and return its progress. Chapter 10 covers the separate problem of managing information across a longer context.

Run the [complete example](example/README.md) with Python 3.10 or later:

```bash
cd docs/agent-notes/09-planning-and-task-decomposition/example
python3 todo_write.py
python3 -m unittest -v
```

The tests check that updates replace the current plan, invalid updates leave it intact, and the plan handler remains separate from the saved-job lookup. They verify the local application behavior, not a model's planning quality. You can download [`todo_write.py`](example/todo_write.py).

??? note "Complete runnable program"

    ```python
    --8<-- "agent-notes/09-planning-and-task-decomposition/example/todo_write.py:complete-program"
    ```

I now think of a plan as a small, inspectable part of the harness: it helps the Agent keep track of what it has proposed and what it has marked complete. The work still comes from its tools, and completion still needs evidence.

## References

- Wang et al., [Plan-and-Solve Prompting](https://aclanthology.org/2023.acl-long.147/), ACL 2023; checked 2026-12-01. Its results cover the models, tasks, and benchmarks studied in that paper.
- Yao et al., [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629), 2022; checked 2026-12-01. This research interleaves actions with observations; it does not guarantee that a plan is correct.
- shareAI-lab, [`s05_todo_write` lesson](https://github.com/shareAI-lab/learn-claude-code/blob/448c75bb596917ad196cc1fb7558f459c5c50fdd/s05_todo_write/README.md) and [source code](https://github.com/shareAI-lab/learn-claude-code/blob/448c75bb596917ad196cc1fb7558f459c5c50fdd/s05_todo_write/code.py), commit `448c75bb596917ad196cc1fb7558f459c5c50fdd`; checked 2026-12-01.
