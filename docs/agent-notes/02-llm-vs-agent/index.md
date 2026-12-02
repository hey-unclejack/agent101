# LLM vs Agent

*Uncle Jack's Agent Notes · Updated 2026-12-02 · About 7 minutes*

<!-- lesson-layer: plain -->

## The answer depends on what the system can see

Imagine I paste a saved bookstore job into a chat and ask, “Which of my saved jobs lists daytime hours?” The description says what the job involves. It says nothing about hours.

A **large language model (LLM)** is a model trained on large amounts of data so it can do things like answer a question or summarize text. One way to understand how it generates an answer is to look at **tokens**, the chunks of text it processes. A token might be a word, part of a word, or punctuation. The model estimates which chunks fit the text it has received. [Google's introduction to large language models](https://developers.google.com/machine-learning/crash-course/llm)

In my first chat, the model can explain that the pasted listing gives no hours. It has enough information to summarize that listing. To compare my other saved jobs, I would need to paste those descriptions too.

## The same question with permission to search

Now imagine a job-search Agent that I have allowed to search my saved listings. It can ask the application to look up the records, then use the results to answer. In this fictional example, it finds a different listing, a customer support role with stated daytime hours. It can point me to that listing and keep the bookstore schedule marked as unknown.

The same LLM could power both chats. What changed was the information and actions available to the system.

<!-- visual-id: llm-agent-comparison -->
| Same question about daytime work | Model with one pasted listing | Agent with access to saved listings |
|---|---|---|
| Starting evidence | Bookstore description | Bookstore description and a way to search |
| What the system can do | Answer from the pasted text | Search the saved listings and inspect results |
| Where new evidence comes from | I can paste another listing | The application sends the search results to the model |
| An answer the evidence supports | “The bookstore listing gives no hours.” | “The saved support role lists daytime hours. The bookstore hours are unknown.” |

If all I want is a summary of one listing, pasting it is enough. I would use the Agent when it saves me the work of finding and comparing records. Its answer still depends on what was saved and what the lookup found.

## The chat box hides the boundary

This distinction became clearer once I stopped judging products by their user
interface. A plain chatbot and a capable agent may both appear as one text box.
The visible conversation does not tell me where the work happens.

Instead, I ask:

- Did the model only return content, or did a surrounding system carry out an
  action?
- Did the result of that action become evidence for the next decision?
- Who retained task state, checked permission, and decided to continue or stop?

OpenAI's current practical guide draws a similar boundary: simple chatbots and
single-turn LLM applications that do not control task execution are not agents;
agents combine a model's decisions with tools and guardrails in a larger
system.
[The guide describes this as a system-level design choice.](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/)

This is still not a universal certification test. *Agent* remains a loosely
used product term, and real systems sit on a spectrum. The questions are useful
because they reveal responsibilities that a label can hide.

## Action makes mistakes more consequential

Connecting an LLM to tools does not make its judgment automatically correct.
It changes what can happen when the judgment is wrong.

An inaccurate explanation may waste my time. An Agent can also search the wrong set of saved jobs or repeat a lookup that
was already unhelpful. The search result can help it notice and correct the
mistake, but repeated searches can waste time.

So the useful comparison is not “limited LLM” versus “smart agent.” The agent
inherits the model's strengths and weaknesses, then adds access, state,
feedback, and consequences. That is why permissions, evidence, and stopping
conditions are part of the product—not optional decorations.

<!-- lesson-layer: advanced -->

## A tool call has not done the work yet

This is the technical boundary I most often see blurred.

An LLM can return a structured tool call such as “search my saved jobs for daytime roles.”
That output describes a requested action. When the application provides the
tool, it checks the request, performs the lookup, and sends the result back
for another model call. OpenAI's current
function-calling documentation specifies this as a multi-step exchange between
the application and the model.
[The application, not the model response, executes the function.](https://developers.openai.com/api/docs/guides/function-calling)

```mermaid
sequenceDiagram
    %% visual-id: tool-call-execution-boundary
    accTitle: The boundary between a model tool call and an executed action
    accDescr: A user gives a task to an agent runtime. The runtime asks the model for a next step, checks and executes the proposed tool call, returns the observation to the model, and finally reports the result with evidence.
    actor User
    participant Runtime as Agent runtime
    participant Model as LLM
    participant Tool as Allowed tool
    User->>Runtime: Find saved jobs with daytime hours
    Runtime->>Model: Task, context, and available actions
    Model-->>Runtime: Request a saved-job search
    Runtime->>Runtime: Check permission and limits
    Runtime->>Tool: Search saved listings
    Tool-->>Runtime: Return a listing with daytime hours
    Runtime->>Model: New observation and updated context
    Model-->>Runtime: Final answer
    Runtime-->>User: Answer and matching listing
```

Some providers host tools on their own infrastructure, so the handoff may be
hidden behind one API. The responsibility has not disappeared; it has moved
inside the provider's product boundary.

This also explains why a model can *describe* a successful action that never
happened. Text about an action is not evidence of execution. In this case, the saved listing returned by the lookup supplies the evidence.

## The same model can sit inside different products

Once the boundaries are visible, several confusing cases become easier:

- A chat application can call an LLM repeatedly while the person supplies every
  next instruction. Multiple turns alone do not make it an agent.
- An LLM can propose a tool call without having permission to execute it. Tool
  syntax alone does not prove that an action occurred.
- An agent can sometimes finish after one action. A minimum number of steps is
  not a useful definition.
- Two agents using the same model can behave differently because their tools,
  instructions, permissions, stored state, and stop conditions differ.

Anthropic's current managed-agents research gives these responsibilities useful
names: the model and the loop that calls it form the decision side, while tools
and a sandbox form the execution side. The exact architecture varies, but the
separation between deciding and doing is durable.
[Anthropic describes that boundary as “brain” and “hands.”](https://www.anthropic.com/research/managed-agents)

We will examine that surrounding harness in chapter 4. For now, the important
point is simply that model capability does not determine the whole agent.

## The note I want to keep

When I encounter a new AI product, I no longer ask only, “Which model does it
use?” I also ask:

1. What context reaches the model?
2. Which actions can the surrounding system actually execute?
3. What evidence comes back after each action?
4. Who controls state, permission, retries, and stopping?
5. What can I inspect before I trust the claimed result?

The LLM matters enormously. It may supply much of the interpretation and
decision-making. But the Agent is the whole bounded system that turns those
model outputs into controlled work.

My shortest version therefore survives, with one footnote in the margin:

> **An LLM produces an output. An agent carries a job forward—and the system,
> not the model alone, is responsible for what actually happens.**

## References

- Google for Developers,
  [“Introduction to Large Language Models”](https://developers.google.com/machine-learning/crash-course/llm),
  accessed 2026-11-27.
- OpenAI,
  [“A practical guide to building agents”](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/),
  published 2026-01-15; accessed 2026-11-27.
- OpenAI API documentation,
  [“Function calling”](https://developers.openai.com/api/docs/guides/function-calling),
  accessed 2026-11-27.
- Anthropic,
  [“Scaling Managed Agents: Decoupling the brain from the hands”](https://www.anthropic.com/research/managed-agents),
  published 2026-04-08; accessed 2026-11-27.
