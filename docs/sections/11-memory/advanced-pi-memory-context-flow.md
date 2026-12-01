# Advanced: How a Pi Memory Extension Connects Memory to Context (Optional)

*Uncle Jack's Agent Notes · Source checked 2026-12-01 · About 7 minutes*

A note on disk is not yet a note the model can use. The missing part is the path back into a later request.

This reading follows `pi-memory` `v0.4.2`, a third-party extension listed in Pi's package directory. It is a case study of one implementation; it is not a built-in Pi core memory feature or a general definition of Agent memory. ([Package listing](https://pi.dev/packages/pi-memory?name=pi-coding-agent); [pinned release](https://github.com/jayzeng/pi-memory/releases/tag/v0.4.2).)

<!-- lesson-layer: plain -->

## Saving a note and using it later are separate steps

In Chapter 11, Northstar saved a job preference so it could help with a later comparison. Pi's `pi-memory` extension makes the same two-part idea visible in code: one part saves a note; another part prepares saved notes for a later model request.

Here is the path in ordinary language:

1. The user asks the assistant to remember a preference.
2. The model can request the extension's memory-writing tool.
3. The extension writes the note to a Markdown file on disk.
4. Before a later agent turn, the extension gathers a bounded set of saved notes and adds them to the system prompt—the instructions and context sent to the model.

The model does not read the file system by magic. The extension provides the tool and does the file work; the pre-turn step brings saved text into the next request. Pi's extension system allows add-on code to register tools and participate in the agent lifecycle. ([Pi extensions guide, `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/extensions.md).)

There is a trade-off in this particular extension. Its default path adds a bounded baseline of memory to the prompt; it is not necessarily a fresh search for only the note that matches the current question. The extension also offers an optional search path. Those are design choices, not requirements for every memory system.

The useful question is still the one from the main chapter: **what gets saved, and what should become available to this request?** The rest of this reading follows how one Pi extension answers it.

<!-- lesson-layer: advanced -->

## First, the model requests a write

The extension registers a tool named `memory_write`. Its description tells the model when it can use the tool and exposes two destinations: `long_term` for durable facts and preferences, and `daily` for an append-only daily log. The tool request supplies the content and destination; the extension's handler performs the write. ([Tool definition in `index.ts` at `v0.4.2`](https://github.com/jayzeng/pi-memory/blob/v0.4.2/index.ts#L1634-L1656).)

For a long-term write, the handler appends or replaces text in `MEMORY.md` and adds a timestamp and session identifier. A daily write goes to that day's file instead. The extension returns a tool result after writing, so the model can continue with the conversation. ([Write behavior in the same pinned source](https://github.com/jayzeng/pi-memory/blob/v0.4.2/index.ts#L1656-L1753).)

That division matters: a tool description can guide when the model asks to save something, but the extension is what makes the request persistent. It also means that “the model said it would remember” is not proof that a file was updated; the tool result is part of the observable path.

## Then, the extension builds the next prompt

The extension's `buildMemoryContext` function reads selected files and assembles a memory block. In this release, the order gives open scratchpad items and today's log priority, then includes optional search results, long-term notes, and yesterday's log. Each part has a limit, and a second limit bounds the combined block. ([Context builder at `v0.4.2`](https://github.com/jayzeng/pi-memory/blob/v0.4.2/index.ts#L780-L868).)

Pi's `before_agent_start` hook is the connection to the next model call. It obtains the assembled memory text and returns an updated system prompt with a Memory section. If there is no memory text, it returns without adding one. ([Pre-turn hook at `v0.4.2`](https://github.com/jayzeng/pi-memory/blob/v0.4.2/index.ts#L1539-L1584).)

The path is now complete:

> model requests a memory write → extension saves a file → a later hook assembles selected text → Pi sends the updated prompt to the model

The database in Chapter 11 and these Markdown files are different storage choices. The shared idea is the handoff from durable storage to a later request.

## The default path is a bounded snapshot, not a fresh search

In `v0.4.2`, the default snapshot mode is `stable`. The extension builds a memory snapshot at defined points, then reuses those same prompt bytes between refreshes. A long-term write marks the snapshot for refresh before a later turn; the code also refreshes it at session start and other checkpoints. The source comments connect this choice to keeping prompt prefixes stable for local model caches. ([Snapshot logic at `v0.4.2`](https://github.com/jayzeng/pi-memory/blob/v0.4.2/index.ts#L1384-L1411); [long-term write refresh marker](https://github.com/jayzeng/pi-memory/blob/v0.4.2/index.ts#L1698-L1717).)

That choice has a cost: the default memory block is a bounded set of ambient notes, not a guarantee that every included item is relevant to the current question. With `per-turn` mode and qmd available, the extension can search using the current prompt and include matching results. In the default mode, the model can instead request `memory_search` when it needs older context. qmd and its search behavior are optional additions, so they are outside this walkthrough. ([Mode and hook behavior at `v0.4.2`](https://github.com/jayzeng/pi-memory/blob/v0.4.2/index.ts#L1539-L1563); [package guide](https://github.com/jayzeng/pi-memory/tree/v0.4.2).)

This is the implementation's central trade-off: **how much memory should be present before the model knows what the user will ask?** A broad baseline may help with recurring preferences, while a fresh search can be more selective and adds another retrieval step. Neither choice guarantees that a saved note is accurate, current, or appropriate to use.

## What transfers beyond Pi

The file layout, tool names, event hook, snapshot mode, and character limits belong to `pi-memory` `v0.4.2`. Other Agent systems may use a database, a search service, or a different prompt-building step.

The reusable design question is simpler: **what writes the record, what chooses it later, and where does it enter the model request?** If one of those steps is missing, persistent data may exist without helping the next interaction. If too much is included, memory can become noise. The parent chapter's questions about source, freshness, correction, and forgetting still apply.

## References

- Pi, [Extensions guide at `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/extensions.md), checked 2026-12-01.
- `pi-memory`, [`index.ts` at `v0.4.2`](https://github.com/jayzeng/pi-memory/blob/v0.4.2/index.ts), checked 2026-12-01.
- `pi-memory`, [release `v0.4.2`](https://github.com/jayzeng/pi-memory/releases/tag/v0.4.2), released 2026-08-11; checked 2026-12-01.
- Pi, [`pi-memory` package directory entry](https://pi.dev/packages/pi-memory?name=pi-coding-agent), checked 2026-12-01.
