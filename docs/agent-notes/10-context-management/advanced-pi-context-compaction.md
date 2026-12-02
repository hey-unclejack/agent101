# 10. (Optional) How Pi Compacts Context

*Uncle Jack's Agent Notes · Pi `v1.7.0` source checked 2026-12-02 · About 7 minutes*

In the main chapter, I separated the conversation a system keeps from the information it sends to a model for one response. Pi makes that distinction concrete: its coding agent can keep the session record while building a shorter context for a later request.

<!-- lesson-layer: plain -->

## A shorter request does not mean the session vanished

Imagine Pi has been helping with a coding task for a while. The session includes the original request, follow-up messages, and results from tools. As the work grows, sending all of that forward may no longer fit the model's available context.

Pi can summarize an older part of the active session and keep a more recent part in view. It saves that summary and a marker for where the retained part begins. The old entries remain in the session record; the next model request uses the summary and the retained entries instead of replaying the whole earlier stretch.

That is the useful distinction: **compaction changes the view used for the next request; it does not simply erase the session history.** A summary still has a cost. It may leave out an exact command, an error detail, or the reason behind a decision. If that detail matters later, the system may need to retain it explicitly or look it up again.

The walkthrough below is specific to Pi's coding agent at release `v1.7.0`. Other agents may use different triggers, summaries, or ways to retain history.

<!-- lesson-layer: advanced -->

## First, Pi checks whether the active context is near its limit

Pi's automatic path compares the context it is using with a threshold based on the model's context window and a reserved amount of room. In the `v1.7.0` source, the check is expressed as:

> `contextTokens > contextWindow - reserveTokens`

The reserve sets when Pi begins compaction; it does not guarantee a fixed amount of output room. In this release, the default reserve is 16,384 tokens, and the setting is configurable. That number describes this version's default; it is not a recommended value for every model or application. Pi also offers a manual `/compact` command. ([Pi v1.7.0 compaction reference](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/compaction.md?plain=1#L27-L41); [threshold implementation](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/compaction/compaction.ts#L267-L269), checked 2026-12-02.)

The check is conditional. When the threshold is not crossed, Pi continues with the existing context projection. When it is crossed, the session prepares a compaction before continuing. The sequence diagram shows that one path; it is not a claim that every turn triggers a summary.

<!-- visual-id: pi-context-compaction -->
```mermaid
sequenceDiagram
    %% visual-id: pi-context-compaction
    accTitle: Pi's automatic context compaction
    accDescr: AgentSession checks whether the active context exceeds the configured threshold. If it does, compaction logic selects an older span from the active projection, asks the model to summarize it, and returns the summary with a retained-entry boundary. AgentSession appends a compaction entry to session history, rebuilds the active projection from that summary and retained entries, and sends the next request. If the threshold is not crossed, this compaction path is skipped.
    participant S as AgentSession
    participant C as Compaction logic
    participant H as Session history
    participant M as Model
    alt Threshold crossed
        S->>C: Prepare from active context projection
        C->>C: Choose older span and recent boundary
        C->>M: Summarize older messages
        M-->>C: Summary
        C-->>S: Summary + firstKeptEntryId
        S->>H: Append CompactionEntry
        S->>H: Build active projection
        Note over S,H: Summary + entries from retained boundary onward
        S->>M: Send next model request
    else Threshold not crossed
        S->>M: Send request with existing projection
    end
```

The important thing to follow is the order: Pi selects from the active context, saves the summary and its boundary, then builds the next view. The session history is not the same thing as that view.

## The cut point is chosen from the active projection

Pi's `prepareCompaction` works from a projection of the session path: the entries that make up the active branch's current conversation view. It looks backward through that view to leave a configured amount of recent context, then separates the older messages to summarize from the messages to keep. In `v1.7.0`, the default recent-context target is 20,000 tokens; it is configurable and should not be read as an exact guarantee about the final request size. ([Pi v1.7.0 `prepareCompaction`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/compaction/compaction.ts#L861-L901); [cut-point logic](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/compaction/compaction.ts#L791-L818), checked 2026-12-02.)

The cut point also has to respect message structure. For example, a tool result belongs with the tool call that produced it. Splitting those apart would leave an incomplete exchange in the retained context. Pi's rules account for that, and its documentation describes special handling for a long user-message span that cannot fit neatly at the boundary. The implementation has more edge cases than this short trace; the point here is that compaction is not just “delete the oldest fixed number of messages.” ([Pi v1.7.0 compaction boundaries](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/compaction.md?plain=1#L100-L136), checked 2026-12-02.)

## The saved entry changes what the next request sees

After creating the summary, Pi appends a `CompactionEntry` to the session. Among other fields, it contains the summary and a `firstKeptEntryId`: the identifier for the first entry that remains after the summarized span. When Pi later builds the context projection, it uses the compaction summary and entries at or after that boundary. The earlier raw entries remain in the session file, but they are not all replayed into the normal active projection. ([Pi v1.7.0 compaction entry and projection](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/session-format.md?plain=1#L224-L248); [append and rebuild](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/agent-session.ts#L3345-L3350); [entry fields](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/compaction.md?plain=1#L140-L156), checked 2026-12-02.)

This makes the saved entry more than a short note. It connects two parts of the session: the summary standing in for older context, and the retained entries that continue from a known point. Repeated compactions can build on a prior summary rather than starting from the original session every time. ([Pi v1.7.0 repeated compactions](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/compaction/compaction.ts#L715-L731), checked 2026-12-02.)

Pi's default coding-agent compaction can also carry details such as files read or modified. Those details are specific to the coding agent and are not part of a general definition of compaction, so they are not needed to understand the main path. ([Pi v1.7.0 file-operation tracking](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/compaction/compaction.ts#L1044-L1058), checked 2026-12-02.)

## What this Pi case helps me see

The reusable lesson is to ask two separate questions: **what does the system retain, and what does it send next?** Pi answers them with a session record and a projected context. Its threshold, cut-point rules, reserve values, and `CompactionEntry` format are implementation choices for this release, not requirements for every Agent.

Compaction also cannot guarantee that a summary preserves every fact needed for future work. Pi's session may still contain older entries, but the active model request does not automatically receive all of them. If a later step needs a precise detail, the application must retain it in the active view or retrieve it from an available source.

For a broader view of how Pi assembles the active branch with its system prompt, context files, tools, and skills, see the version-pinned [Pi sessions and context reference](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/sessions.md?plain=1#L52-L62). This companion stays focused on the compaction path; branch summaries, extensions, and provider-overflow recovery are separate mechanisms.

## References

- Pi, [Compaction reference, v1.7.0](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/compaction.md), checked 2026-12-02.
- Pi, [`compaction.ts`, v1.7.0](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/compaction/compaction.ts), checked 2026-12-02.
- Pi, [`agent-session.ts`, v1.7.0](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/agent-session.ts), checked 2026-12-02.
- Pi, [Sessions and context, v1.7.0](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/sessions.md), checked 2026-12-02.
