# LLM vs Agent

*Uncle Jack's Agent Notes · Updated 2026-11-27 · About 7 minutes*

<!-- lesson-layer: plain -->

## The answer first

An LLM produces an output. An agent carries a job forward.

That is the shortest version I keep in my notes. It is useful, but slightly
too neat, so here is the more careful version:

> An LLM is a model that turns the context it receives into an output. An agent
> is a bounded software system that uses a model, available actions, and
> observed results to work toward a goal.

The LLM may be the part that interprets the request, drafts an answer, or
proposes the next action. It still does not inspect a private repository, run a
command, or change a file merely because its answer says that it did. Those
things require a surrounding system with access, execution, state, and rules.

Google's current introduction describes a language model at its foundation as
estimating the probability of tokens or token sequences in context. Modern
LLMs can produce impressively rich outputs, but the model operation and the
product around it are not the same object.
[That distinction starts with the definition of the model itself.](https://developers.google.com/machine-learning/crash-course/llm)

## One request, two very different situations

Suppose I write:

> Find out why this test fails and fix it.

If I send only the error message to an LLM, it may explain the likely cause and
draft a plausible patch. That can be excellent help. But it has not seen files
I did not provide. It has not run the failing test. It cannot honestly report
that the fix passed.

Now give a coding agent explicit access to the repository and a command
environment. The system can inspect the relevant files, run the test, edit the
code, observe the next result, and either continue or stop. One current
coding-agent platform exposes these kinds of capabilities: file editing, command or
code execution, and artifact production.
[OpenAI documents one current managed example.](https://developers.openai.com/api/docs/guides/agents-api/overview)

The agent may use an LLM to decide which file to inspect or which edit to try.
It may even use the same LLM that produced the first answer. What changed was
not necessarily the model. What changed was the system around it.

<!-- visual-id: llm-agent-comparison -->
| For the same debugging request | LLM alone | Coding agent with permission |
|---|---|---|
| Evidence it can inspect | Only the context supplied in the request | Repository files and command results exposed by the system |
| What it produces first | An explanation, patch suggestion, or proposed action | A proposed next action that the surrounding software may execute |
| Who changes the repository | A person or another application | The surrounding agent software, through an allowed tool |
| How new evidence returns | Someone must send it in another request | Tool results can be returned to the system as observations |
| Honest deliverable | Advice or a proposed patch | A changed workspace plus inspectable evidence—or a clear failure |

The word *permission* in the heading matters. An agent cannot read or change
whatever it wants. It can only act through the access and tools its system
provides.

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

An inaccurate explanation may waste my time. An inaccurate agent action may
edit the wrong file, send the wrong message, spend money, or repeatedly follow
a bad assumption. Observations can help the system detect and repair mistakes,
but a feedback loop can also repeat and amplify them.

So the useful comparison is not “limited LLM” versus “smart agent.” The agent
inherits the model's strengths and weaknesses, then adds access, state,
feedback, and consequences. That is why permissions, evidence, and stopping
conditions are part of the product—not optional decorations.

<!-- lesson-layer: advanced -->

## A tool call has not done the work yet

This is the technical boundary I most often see blurred.

An LLM can return a structured tool call such as “run this test.” That output
describes a requested action. For a client-side tool, the surrounding
application still has to validate the request, execute the command, collect the
result, and send that result back for another model call. OpenAI's current
function-calling documentation specifies this as a multi-step exchange between
the application and the model.
[The application, not the model response, executes the function.](https://developers.openai.com/api/docs/guides/function-calling)

<div class="agent101-wide-diagram" markdown="1">

```mermaid
sequenceDiagram
    %% visual-id: tool-call-execution-boundary
    accTitle: The boundary between a model tool call and an executed action
    accDescr: A user gives a task to an agent runtime. The runtime asks the model for a next step, checks and executes the proposed tool call, returns the observation to the model, and finally reports the result with evidence.
    actor User
    participant Runtime as Agent runtime
    participant Model as LLM
    participant Tool as Allowed tool
    User->>Runtime: Fix the failing test
    Runtime->>Model: Task, context, and available actions
    Model-->>Runtime: Proposed tool call: run the test
    Runtime->>Runtime: Check permission and limits
    Runtime->>Tool: Execute the allowed command
    Tool-->>Runtime: Return test output
    Runtime->>Model: New observation and updated context
    Model-->>Runtime: Next action or final answer
    Runtime-->>User: Outcome and evidence
```

</div>

Some providers host tools on their own infrastructure, so the handoff may be
hidden behind one API. The responsibility has not disappeared; it has moved
inside the provider's product boundary.

This also explains why a model can *describe* a successful action that never
happened. Text about an action is not evidence of execution. A command result,
changed file, transaction record, or other environmental observation is.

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
- OpenAI API documentation,
  [“Agents API”](https://developers.openai.com/api/docs/guides/agents-api/overview),
  accessed 2026-11-27.
- Anthropic,
  [“Scaling Managed Agents: Decoupling the brain from the hands”](https://www.anthropic.com/research/managed-agents),
  published 2026-04-08; accessed 2026-11-27.
