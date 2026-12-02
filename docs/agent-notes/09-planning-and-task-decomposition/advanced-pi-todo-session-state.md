# 09. (Optional) How Pi Keeps a To-Do List in Session History

*Uncle Jack's Agent Notes · Source checked 2026-12-02 · About 6 minutes*

I used to picture an Agent's task list as one board that stayed the same while the conversation moved forward. That picture breaks when a person goes back to an earlier point and tries a different path. Pi's todo extension tries to rebuild the list from tool results on the selected path. What it can recover depends on how those results were stored.

This is a source reading of Pi `v1.7.0`, not a description of every Agent or a built-in Pi todo feature. The project labels it an extension example. [The pinned source](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L1-L9) and [extension guide](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/extensions.md?plain=1#L3283-L3294) make that boundary clear.

<!-- lesson-layer: plain -->

## A plan can take a different path

Let's stay with the Northstar Books job-search assistant. I ask it to compare a saved customer-support job with my preferences and draft an application note without sending it. The assistant starts a list: read the listing, compare its requirements, draft a note, and check the claims.

Suppose I then return to an earlier point in the conversation and ask about a different listing. The new path may have different facts and different completed steps. If the assistant keeps showing the list from the first path, it can mark work complete in the wrong version of the conversation. The notes made before the paths split belong to both. After the split, each route can record different steps, so the second path should not silently inherit later updates from the first.

This is like keeping notes in a notebook with branches. Each path records the updates made on that path. When I open one path, the checklist should match the notes that led to it. The list still does not perform the research or prove that a task is done; it records the progress the system has reported.

Pi's example attaches the list to each todo tool result. When the session opens or I move to another branch, the extension reads the records for the chosen path. There is a catch in `v1.7.0`: if I add “Read the listing,” check it off, and return to the point where I added it, the running session can still show it checked. The copy saved to disk before the toggle still records it as unchecked. [The add and toggle actions show how the two records can diverge](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L164-L195).

**A task list that follows a conversation branch needs a record that later changes cannot rewrite.** This extra bookkeeping is useful when users try different paths from shared history. A simple conversation that never branches may only need a current list.

<!-- lesson-layer: advanced -->

## The tool result carries the list

The Pi example keeps `todos` and `nextId` in memory. A `todo` result includes readable text and a `details` object with the action, the list, and the next ID. The usual `[...todos]` copy makes a new array whose entries point to the same todo objects. [Result fields](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L18-L29) · [Working state](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L105-L108) · [Tool implementation](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L135-L218)

Pi attaches the result to the session history, whose entries form a tree. The extension can look up the last list on the chosen path without redoing every add or toggle. Storing the entire list in each result repeats data but makes that lookup direct. [Session file format](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/session-format.md?plain=1#L1-L5) · [How Pi stores the message](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/session-manager.ts#L1220-L1235)

## Rebuild from the branch that is open

The `reconstructState` function clears `todos` and resets `nextId`. It walks the current branch from oldest to newest and looks for results from the `todo` tool. For each matching result with `details`, it assigns `details.todos` and `details.nextId` directly to the working state. That leaves the extension using the last matching record on the path. [Reconstruction function](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L110-L129) · [Branch traversal order](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/session-manager.ts#L1487-L1501)

The extension reconstructs the list on `session_start` and `session_tree`, which includes navigating to another branch. The interactive `/todos` command displays the resulting working list. [Event subscriptions](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L131-L133) · [Command registration](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L290-L304)

## Returning to an earlier branch can keep a later check mark

Calling `toggle` changes `todo.done` on the existing object. Since the earlier `add` result still points to that object, reading only the add result from the in-memory branch can now show `done: true`. In a local check, I called the original extension's `add`, `toggle`, and reconstruction handlers with stubbed session and event handling. Running `list` on the branch containing only the original add result showed `[x]`. I then loaded the add result from the JSON saved before the toggle, rebuilt the list, and ran `list` again. It showed `[ ]`. [Add and toggle implementation](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L164-L195)

In a disk-backed Pi session, the session manager serializes each appended entry to JSON Lines, one JSON object per line. Changing the in-memory todo object later does not rewrite the JSON already appended for the add result. The record on disk and the record still in memory can therefore report different states for the same point in the branch. [Session manager persistence](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/session-manager.ts#L1184-L1209)

The task list still depends on tool updates. If a step was never recorded, this extension cannot reconstruct it from the task history. And a `done` mark only says what the extension's state reports; it does not verify that the listing was read or that a draft is accurate. Chapter 9's evidence checks still matter.

The earlier [TodoWrite implementation reading](advanced-todowrite-implementation.md) follows a different choice: its manager keeps task state in process memory and adds a periodic reminder. Pi's extension shows why the lifetime of a history record matters when restoring a branch. Neither design proves that the model decomposed the task well or completed it correctly. Chapter 10 takes up the broader problem of managing session context and information over time.

## References

- Pi, [`todo.ts` extension example at `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts), checked 2026-12-02.
- Pi, [`session-format.md` at `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/session-format.md), checked 2026-12-02.
- Pi, [Extensions guide at `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/extensions.md), checked 2026-12-02.
- Pi, [Session manager at `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/session-manager.ts), checked 2026-12-02.
