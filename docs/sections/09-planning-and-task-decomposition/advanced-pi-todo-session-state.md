# Advanced: How Pi Keeps a To-Do List in Session History (Optional)

*Uncle Jack's Agent Notes · Source checked 2026-12-01 · About 6 minutes*

I used to picture an Agent's task list as one board that stayed the same while the conversation moved forward. That picture breaks when a person goes back to an earlier point and tries a different path. Pi's optional todo extension has a useful answer: record task snapshots with the conversation history, then rebuild the list for the path that is open.

This is a source reading of Pi `v1.7.0`, not a description of every Agent or a built-in Pi todo feature. The project labels it an extension example. [The pinned source](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L1-L9) and [extension guide](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/extensions.md#L1-L15) make that boundary clear.

<!-- lesson-layer: plain -->

## A plan can take a different path

Let's stay with the Northstar Books job-search assistant. I ask it to compare a saved customer-support job with my preferences and draft an application note without sending it. The assistant starts a list: read the listing, compare its requirements, draft a note, and check the claims.

Suppose I then return to an earlier point in the conversation and ask about a different listing. The new path may have different facts and different completed steps. If the assistant keeps showing the list from the first path, it can mark work complete in the wrong version of the conversation. The notes made before the paths split belong to both. After the split, each route can record different steps, so the second path should not silently inherit later updates from the first.

This is like keeping notes in a notebook with branches. Each path records the updates made on that path. When I open one path, the checklist should match the notes that led to it. The list still does not perform the research or prove that a task is done; it records the progress the system has reported.

Pi's example shows one way to do this. Its todo list is an optional extension. As the list changes, the extension records a copy with the tool result. When the session opens or I move to another branch, it rebuilds the visible list from the updates on that path. Shared history before the split stays shared; only the updates after it can differ. That can help when a product supports trying alternate directions. For a simple conversation that never branches, this extra bookkeeping may not add much.

The takeaway is small: **when task state should follow a conversation branch, keep a recoverable record of the state along that branch.** A checklist remains a record, not proof that the work behind it happened.

<!-- lesson-layer: advanced -->

## The extension keeps a working copy and history snapshots

The Pi example keeps `todos` and `nextId` in memory while it is running. When the `todo` tool returns, the result has two useful parts: readable text for the tool interaction and a `details` object containing the action, a copy of the todo items, and the next ID. That copy is the snapshot that lets the extension rebuild state later. [The state shape and tool results are in the pinned source](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L16-L32) and [the tool implementation](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L125-L204).

The in-memory array is convenient for the next tool call. The snapshots in the session history provide the record the extension can read after that working copy is gone or the user has selected another path. The source comment says the extension stores state in tool-result `details` rather than in a separate file. [Pi's session format describes entries as a tree of linked history records](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/session-format.md#L1-L4).

The extension stores the resulting list with each action, rather than recording only a small instruction such as “add this item.” Rebuilding can then use the latest snapshot on the chosen path instead of repeating every earlier add or toggle. That makes restoration direct, though it also means snapshots repeat the current list in the history. This is one implementation trade-off, not a requirement for every todo system.

## Rebuild from the branch that is open

The `reconstructState` function starts by clearing `todos` and resetting `nextId`. It then walks the entries returned for the current session branch. It skips entries that are not messages, and skips messages that are not results from the `todo` tool. For each matching result with `details`, it replaces the working copy with that snapshot. Since it visits the branch in order, the last todo snapshot on that path becomes the current state. [The reconstruction function is here](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L97-L120).

The extension runs this reconstruction when a session starts and when the session tree changes. That second event matters: moving back to another branch can change which task updates belong in the current list. Pi's example responds by reading that branch again, rather than carrying forward or merging the in-memory list from the branch I just left. [The event subscriptions are here](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L121-L123).

The extension also registers `/todos`, which shows the current list to the person. That display reads the same working copy; it does not decide whether the tasks were truly completed. [The command registration is here](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L269-L282).

## What this design gives us—and what it does not

The design connects a task list to the history path that produced it. A separate implementation might use a file, database, or another event log; Pi's example uses snapshots attached to tool results and rebuilds its memory from the selected branch. That is a design choice, not a universal requirement.

The task list still depends on tool updates. If a step was never recorded, this extension cannot reconstruct it from the task history. And a `done` mark only says what the extension's state reports; it does not verify that the listing was read or that a draft is accurate. Chapter 9's evidence checks still matter.

The earlier [TodoWrite implementation reading](advanced-todowrite-implementation.md) follows a different choice: its manager keeps task state in process memory and adds a periodic reminder. Pi's extension adds a closer look at state that follows a selected conversation branch. Neither design proves that the model decomposed the task well or completed it correctly. Chapter 10 takes up the broader problem of managing session context and information over time.

## References

- Pi, [`todo.ts` extension example at `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts), checked 2026-12-01.
- Pi, [`session-format.md` at `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/session-format.md), checked 2026-12-01.
- Pi, [Extensions guide at `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/extensions.md), checked 2026-12-01.
