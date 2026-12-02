# Memory

*Uncle Jack's Agent Notes · Updated 2026-12-01 · About 8 minutes*

“Do I have to repeat that next time?” A useful memory lets an Agent carry a selected fact into a later session. The important part is not just saving it. The Agent has to bring it back when it matters—and be able to correct it when it does not.

<!-- lesson-layer: plain -->

## A preference from yesterday can help today

Let's stay with the Northstar Books job-search assistant. In one session, I tell it: “Please remember that I prefer daytime work in Taipei or remotely.” In a later session, I ask it to compare a saved job listing with my preferences.

If Northstar only has the new request, I may have to repeat myself. But it does not need to send our entire old conversation to the model. It can keep a short record of the preference, then include that record in a later request about a job comparison.

That saved record is a simple form of **Agent memory**: information from an earlier interaction that the system retains and can make available to a later task. The original conversation can remain in a transcript, but a future task benefits only if the system can find and use the relevant part.

<!-- visual-id: memory-across-sessions -->
```mermaid
sequenceDiagram
    %% visual-id: memory-across-sessions
    accTitle: A saved preference reaches a later relevant request
    accDescr: In an earlier session, the user asks Northstar to remember a work-hours preference. The application saves the preference and its source and update time in a memory store. In a later session, the user asks Northstar to compare a job listing with their preferences. The application retrieves the relevant saved preference and sends it with the current request to the model. The model returns a comparison to the application, which replies to the user.
    actor User
    participant App as Northstar assistant
    participant Store as Memory store
    participant Model
    User->>App: Please remember my daytime-work preference
    App->>Store: Save preference, source, and update time
    Store-->>App: Saved
    Note over User,Model: A later session
    User->>App: Compare this listing with my preferences
    App->>Store: Retrieve this user's work-hours preference
    Store-->>App: Preference with source and update time
    App->>Model: Current request + relevant preference
    Model-->>App: Job comparison
    App-->>User: Return comparison
```

The diagram shows the distinction I want to keep: the saved note crosses the session boundary, but it enters the later model request only after the application retrieves it for a related task. A question about book hours, for example, would not need my job-search schedule preference.

## Memory is selected, not everything the Agent has seen

Saving every sentence would create a crowded, hard-to-trust record. Northstar might keep a preference I explicitly asked it to remember, but that does not mean it should turn every job detail, draft, or passing comment into a permanent fact.

The saved information also needs a useful boundary. “Prefers daytime work in Taipei or remotely” is easier to apply than a paragraph of unrelated conversation. Knowing where the note came from and when it was last updated helps the assistant judge whether it still fits. Neither detail proves that the preference is true forever; it gives the user and application something to check.

This matters because memory can be wrong or become stale. Anthropic recently described a case in which an Agent relied on an incorrect saved location until it checked the note against the original session record. That is one observed example, not proof that an Agent will reliably catch its own errors. ([Anthropic, “The components of agent memory,” published 2026-11-06; checked 2026-12-01](https://www.anthropic.com/research/components-of-agent-memory).)

## Memory is different from a shorter conversation

Chapter 10 asked what information belongs in the next request while the same task is underway. **Compaction** can shorten that active context by summarizing earlier messages. Here, the question is what selected information should still be available in a later task or session.

The distinction is practical. A summary can help the same job comparison continue after a long conversation. A saved preference can help with a new listing tomorrow. The tools used to store those things may overlap, but they solve different problems. Anthropic’s definition of Agent memory also separates cross-session knowledge from in-context learning and compaction; that is one source’s framing, not a universal standard. ([Anthropic, “The components of agent memory,” 2026-11-06](https://www.anthropic.com/research/components-of-agent-memory).)

The useful question is not “What can the assistant save?” It is “What should be available later, for which task, and how will we know where it came from?”

<!-- lesson-layer: advanced -->

## A small store can show the whole memory path

The example below uses Python's built-in SQLite database. It is a small file on the computer, so a preference can remain after one command ends and be read by a later command. I use one fictional user and one Northstar preference; there is no model call or outside service.

First, the store needs a place to save a note. Each record is scoped to a user and a key such as `work_hours`. It also keeps the source and the time it was updated. The same user's correction replaces the previous value for that key.

```python
--8<-- "agent-notes/11-memory/example/memory_store.py:schema-and-write"
```

The user and key are separate on purpose. Two users can have different `work_hours` preferences, and a job-search preference is not returned just because it exists in the database. SQLite parameters also keep the values separate from the SQL command that stores them.

The next step is retrieval. For a request that compares a job listing with work preferences, the application can ask for this user's `work_hours` memory. The result includes its source and update time, so the harness can decide whether it belongs in the model request and whether it needs confirmation.

```python
--8<-- "agent-notes/11-memory/example/memory_store.py:scoped-recall"
```

The lookup is exact. This example does not search a sentence for “day shift,” rank similar memories, or decide what the user meant. The application chooses the relevant key and sends the returned item with the current request. LangGraph documents the same architectural distinction in its own framework: state can be persisted, while the node that calls the model chooses which data to include in model input. Its API and terms are LangGraph-specific. ([LangGraph Memory documentation](https://docs.langchain.com/oss/python/langgraph/add-memory#manage-short-term-memory), checked 2026-12-01.)

## A useful memory can change—or be removed

Suppose I later say that I now prefer evening shifts. Saving the correction under the same user and key replaces the earlier value and source. If I ask Northstar to forget the preference, the application can remove that record instead.

```python
--8<-- "agent-notes/11-memory/example/memory_store.py:update-and-forget"
```

Correction and deletion are part of the memory design. If the value changes but the old note stays in use, the assistant may repeat stale advice. If a user asks for deletion, the application should not keep silently reintroducing the same item from another copy it controls.

The complete program brings these pieces together in a small command-line tool. It supports `remember`, `recall`, and `forget`, so you can save a preference in one process and retrieve it in another. Use [`memory_store.py`](example/memory_store.py) with the [setup and verification commands](example/README.md). It runs with Python 3.10 or later and uses the standard library.

```python
--8<-- "agent-notes/11-memory/example/memory_store.py:complete-program"
```

This code is a memory component, not a complete Agent. A real harness still has to decide when to save a new fact, which user and key to query, whether the result is relevant to the current request, and whether to show it to the user for confirmation. A framework can provide storage or search APIs, but it does not remove those decisions. For example, LangGraph distinguishes thread-level persistence from its store for information used across sessions. That is a useful framework-specific implementation, not a required memory taxonomy. ([LangGraph Memory documentation](https://docs.langchain.com/oss/python/langgraph/add-memory), checked 2026-12-01.)

There are also practical limits. This local example uses a user ID as a database key, not as proof of identity. It has no encryption, expiry, or production access controls. A deployed assistant needs safeguards around what it saves and who can retrieve it; the sample only demonstrates the persistence and lookup mechanism.

## A memory is useful only if it earns its place

Memory does not make an Agent automatically wiser. A saved note can be irrelevant, outdated, or wrong. A large collection can make it harder to find the detail that matters. Recent research from Anthropic describes several memory layers and reports that the usefulness of extra organization varied with the task; some questions benefited from a linked knowledge map, while questions answerable from a single source did not show the same benefit. Those findings are tied to the authors' systems and evaluations, not a rule that every Agent needs a wiki or memory hierarchy. ([Anthropic, “The components of agent memory,” 2026-11-06](https://www.anthropic.com/research/components-of-agent-memory).)

For now, I keep four questions beside any saved note: **Why keep it? Where did it come from? When might I need it? How can it be corrected or forgotten?** That is enough to separate useful memory from a pile of old conversation.

Chapter 12 turns to reusable instructions and procedures an Agent can load when a task calls for them. A memory records selected information from experience; a skill explains how to do a kind of work.

## References

- Anthropic, [“The components of agent memory”](https://www.anthropic.com/research/components-of-agent-memory), published 2026-11-06; checked 2026-12-01.
- Anthropic, [“Effective context engineering for AI agents”](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents), published 2025-09-29; checked 2026-12-01.
- LangChain, [LangGraph Memory documentation](https://docs.langchain.com/oss/python/langgraph/add-memory), checked 2026-12-01.
