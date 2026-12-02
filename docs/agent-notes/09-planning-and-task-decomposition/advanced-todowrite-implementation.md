# 09. (Optional) Inside a TodoWrite Implementation

*Uncle Jack's Agent Notes · Updated 2026-12-02 · About 6 minutes*

Chapter 9's job-search assistant keeps a list of steps, but the list does not look up the listing or write the note. I wanted to see how a real harness keeps that same boundary visible. The source I followed is a small lesson in shareAI-lab's coding-agent project, pinned to commit `448c75bb596917ad196cc1fb7558f459c5c50fdd`.

<!-- lesson-layer: plain -->

## A task list can remind without doing the task

In the Northstar Books example, the assistant might mark “read the saved listing” complete after it actually receives the listing. A separate tool performs that lookup. The task list only records the step and its status.

The coding agent in the source uses a tool named `todo_write` for the same planning responsibility. It gives the model a way to create or update a list. The existing tools still do the work. The implementation adds another behavior too: after 3 tool-use rounds without executing `todo_write`, the harness sends the model a reminder to update its todos. The source describes that reminder as part of this particular version, not as a general rule for every Agent. [Its lesson explains the change](https://github.com/shareAI-lab/learn-claude-code/blob/448c75bb596917ad196cc1fb7558f459c5c50fdd/s05_todo_write/README.md?plain=1#L25-L29).

A reminder can bring a plan back into view. It cannot make the model obey the plan, perform a missing action, or prove that a completed step is correct. If you only need the planning idea, Chapter 9 is enough. This optional page follows how one implementation wires it into a coding agent.

<!-- lesson-layer: advanced -->

## The prompt asks; the tool keeps the state

The first change is an instruction in the system prompt: before a multi-step task, use `todo_write` and update statuses along the way. This tells the model what the project expects. It is still an instruction, not a mechanism that guarantees the model will call the tool. [The prompt addition is here](https://github.com/shareAI-lab/learn-claude-code/blob/448c75bb596917ad196cc1fb7558f459c5c50fdd/s05_todo_write/code.py#L56-L60).

The state lives in `TodoManager`. Its `update` method first turns string input into a list, then checks the proposed items. It rejects empty text and unsupported statuses; if a status is missing, the manager defaults it to `pending`. The tool schema separately marks both fields as required. The update may contain at most 20 items, with no more than one marked `in_progress`. The manager builds a new validated list first. Only after the whole list passes does it replace the current one and render the statuses. That order means one invalid item does not leave a half-updated plan. [The manager, validation, and renderer are in the pinned source](https://github.com/shareAI-lab/learn-claude-code/blob/448c75bb596917ad196cc1fb7558f459c5c50fdd/s05_todo_write/code.py#L121-L177).

The handler then prints the rendered list in the terminal and returns it as the tool result. That return matters: the model can see the new task state in the next turn. The manager stores task text and status only. It does not verify that a search happened or that a draft is supported by evidence. A status is a record of what the model submitted, not independent proof of the work. [The handler is at the end of this source region](https://github.com/shareAI-lab/learn-claude-code/blob/448c75bb596917ad196cc1fb7558f459c5c50fdd/s05_todo_write/code.py#L183-L189).

## The new tool uses the existing route

The `TOOLS` list describes `todo_write` and its `todos` input. The `TOOL_HANDLERS` map connects that name to `run_todo_write`, using the same dispatch path as the coding agent's other tools. It does not add a second way to execute work. [The schema and handler registration are here](https://github.com/shareAI-lab/learn-claude-code/blob/448c75bb596917ad196cc1fb7558f459c5c50fdd/s05_todo_write/code.py#L202-L210).

The source puts a limit of 20 items in both the tool schema and the manager's validation. I read that as a useful reminder to check inputs where they enter the application, even when a schema also describes them. The source shows both checks; it does not state why the author chose to duplicate the limit.

## 3 rounds, then a reminder

The loop tracks how many tool-use rounds have passed since the last `todo_write` call. It checks the whole batch of tool calls: if a `todo_write` call passes the pre-tool hook in that round, the counter returns to zero. Otherwise it increases by 1 per round. At 3 rounds, the harness adds a text reminder to the results sent back to the model, then resets the counter. A call that returns a validation error still resets the counter. [The counter and reminder logic are in this part of the loop](https://github.com/shareAI-lab/learn-claude-code/blob/448c75bb596917ad196cc1fb7558f459c5c50fdd/s05_todo_write/code.py#L317-L346).

The reminder is text the model receives in the next round. Tools remain available and the model can continue working. I read that message as a nudge.

The `rounds_since_todo` counter is created inside `agent_loop`, so it starts over when the function is called for a new user request. The task list itself is held by a module-level `TodoManager`; it remains in memory while this process is running, but this code does not save it to disk. Those are implementation boundaries, not promises about every task list. [Counter initialization](https://github.com/shareAI-lab/learn-claude-code/blob/448c75bb596917ad196cc1fb7558f459c5c50fdd/s05_todo_write/code.py#L296-L300) · [Module-level todo manager](https://github.com/shareAI-lab/learn-claude-code/blob/448c75bb596917ad196cc1fb7558f459c5c50fdd/s05_todo_write/code.py#L180-L189).

## What I would carry forward

I would keep the separation: one handler updates the visible plan, and other handlers perform the listed work. I would also return the updated plan so the model can see the state it just changed.

I would not copy the cap of 20 items, the one-active-task rule, or the threshold of 3 rounds without a reason tied to a particular system. They are choices in this commit. And I would still check real results before treating a task as done. A checklist makes the route easier to inspect; evidence tells us whether the work happened.

Chapter 9's [local runnable example](example/README.md) demonstrates task-state updates without a live model or shell tools. This source case adds a view of how one larger coding-agent harness connects its planner to dispatch and loop feedback. It does not show that the model will plan well, keep every status accurate, or complete the requested work correctly. Chapter 10 takes up the separate question of carrying useful information across longer interactions.

## References

- shareAI-lab, [`s05_todo_write` lesson](https://github.com/shareAI-lab/learn-claude-code/blob/448c75bb596917ad196cc1fb7558f459c5c50fdd/s05_todo_write/README.md), commit `448c75bb596917ad196cc1fb7558f459c5c50fdd`; checked 2026-12-02.
- shareAI-lab, [`s05_todo_write/code.py`](https://github.com/shareAI-lab/learn-claude-code/blob/448c75bb596917ad196cc1fb7558f459c5c50fdd/s05_todo_write/code.py), same commit; checked 2026-12-02.
