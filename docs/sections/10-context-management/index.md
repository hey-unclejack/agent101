# Context Management

*Uncle Jack's Agent Notes · Updated 2026-12-01 · About 7 minutes*

An Agent does not become more reliable just because its conversation gets longer. The application still has to decide what information the model should receive for its next response—and what can be left behind.

<!-- lesson-layer: plain -->

## Does the model see everything that happened?

Imagine the Northstar Books job-search assistant has spent several turns looking at saved postings. I now ask it to compare one promising listing with my preferences and draft a short application note. I add the same boundary as before: do not send it.

The assistant may have a record of earlier searches, questions, and results. But the next model request has a limited working space. The information selected for that request is its **context**. It may include my current request, earlier messages, instructions, and results from the assistant's tools. The exact contents depend on how the application and model service are built.

That difference matters. A saved conversation and the information used for one model response are related, but they are not necessarily identical. Some services keep conversation state for an application. The application still needs to know what information is available to the model as it continues.

## Keep the useful details easy to find

For the Northstar task, the current goal and “do not send” instruction must remain clear. Confirmed preferences and the relevant job facts matter too. A long block of unrelated search results may not.

<!-- visual-id: context-management-choices -->
| Choice for older information | Northstar example | What can go wrong |
|---|---|---|
| Keep it | Keep the current goal, the no-send boundary, and facts needed for this comparison. | Keeping every detail can crowd the request with information that no longer helps. |
| Summarize it | Condense a completed lookup to “Taipei; required experience matches; hours not listed.” | The summary may leave out a detail the user later asks about. |
| Omit it | Leave out an unrelated posting that was already rejected. | If it becomes relevant again, the assistant may need to look it up again—or it may no longer be available. |

These are choices, not three mandatory steps. If I ask the assistant to compare every posting it found, an earlier result is no longer unrelated. If a detail could change the recommendation, it should stay explicit or be checked again.

The useful question is not “How much can we fit?” It is “What does the next response need to answer this request correctly?” The answer can change as the task changes.

## A shorter record can lose detail

When a conversation grows, an application may summarize or remove older material to make room for what comes next. This is often called **compaction**. It can preserve a task's broad direction while reducing the active context, but a summary is not a perfect copy of the conversation.

That creates a practical limit. A summary such as “the job seems suitable” may hide why it seemed suitable—or that the work schedule was never listed. If a specific fact still matters, keep the fact itself, not just a vague conclusion. And if the assistant no longer has the source details, it should say so or check them again rather than fill in the gap.

Context management is useful for long or information-heavy tasks. It does not make an inaccurate source accurate, prove that a summary kept every important detail, or give the model access to information it was not given.

<!-- lesson-layer: advanced -->

## The session record and the next request are different views

In Chapter 6, the application sent a question to the model, received a tool request, ran the tool, and returned its result. In a longer task, the application or API may also preserve conversation items across turns. Before the next model response, however, the system still has to work within the model's context window: a bounded token budget for the request. The budget's exact accounting varies by provider and model. For example, OpenAI describes input, output, and reasoning tokens as part of the context window; Anthropic documents system instructions, messages, tool definitions, tool results, and generated output as context-window usage. ([OpenAI: Conversation State](https://developers.openai.com/api/docs/guides/conversation-state); [Anthropic: Context Windows](https://platform.claude.com/docs/en/build-with-claude/context-windows), checked 2026-12-01.)

It helps to keep two questions separate:

1. **What does the system retain as the interaction record?** Some APIs offer ways to chain or persist conversation items; other applications may manage their own record.
2. **What does the next model request use?** It needs to fit the model's limits and contain information relevant to the current response.

These are related design questions, not a promise that every Agent stores a complete transcript or replays it all. OpenAI documents several conversation-state approaches, including manually supplying history, chaining responses, and using a Conversations object. These are product-specific ways to carry state; they do not define one universal Agent architecture. ([OpenAI: Conversation State](https://developers.openai.com/api/docs/guides/conversation-state), checked 2026-12-01.)

## Compaction trades detail for room

One strategy is to replace some older messages with a summary while retaining more recent material. OpenAI and Anthropic both document provider-managed compaction, but their APIs and output formats differ. In both cases, compaction is a feature of that provider's service, not a requirement for every Agent. ([OpenAI: Compaction](https://developers.openai.com/api/docs/guides/compaction); [Anthropic: Compaction at a token threshold](https://platform.claude.com/docs/en/build-with-claude/compaction-threshold), checked 2026-12-01.)

The design trade-off is broader than any one API: reducing earlier context can make space for the next stage, but a summary can drop exact wording, evidence, or uncertainty. A harness should keep task-critical details visible, avoid turning a tentative observation into a confirmed fact, and preserve or recheck source information when precision matters. The right rule depends on the task; neither “keep everything” nor “summarize everything” is safe as a universal rule.

This chapter's example is a design illustration, not a live model run. Anthropic describes context engineering as selecting information for an Agent's limited context and discusses compaction and other strategies for long-running work. That is practitioner guidance, not proof that one arrangement will improve every model or task. ([Anthropic: Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents), published 2025-09-29; checked 2026-12-01.)

## Context management is not durable memory

Here I am asking what to provide for the next response in an ongoing task. The next chapter asks a different question: which information should an Agent retain and retrieve for a later task or session? A summary can help a current task continue, but that alone does not make it a dependable long-term memory.

For now, keep one distinction in mind: **the interaction may be long, but each model request still needs a bounded, useful view of it.**

## References

- OpenAI, [Conversation State](https://developers.openai.com/api/docs/guides/conversation-state), checked 2026-12-01.
- OpenAI, [Compaction](https://developers.openai.com/api/docs/guides/compaction), checked 2026-12-01.
- Anthropic, [Context Windows](https://platform.claude.com/docs/en/build-with-claude/context-windows), checked 2026-12-01.
- Anthropic, [Compaction at a token threshold](https://platform.claude.com/docs/en/build-with-claude/compaction-threshold), checked 2026-12-01.
- Anthropic, [Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents), published 2025-09-29; checked 2026-12-01.
