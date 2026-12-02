# Agent vs Workflow

*Uncle Jack's Agent Notes · Updated 2026-11-27 · About 7 minutes*

<!-- lesson-layer: plain -->

## I drew the line in the wrong place

I used to put workflows on one side and AI Agents on the other:

- a workflow follows rules;
- an Agent uses AI.

That line breaks almost immediately. A workflow can call an LLM at every step.
It can branch, loop, run tasks in parallel, and call tools. An Agent still needs
ordinary code around it. The presence of AI is not the useful difference.

The better question is: **Who decides what happens next?**

In this note, I use *deterministic workflow* for a system where code and
explicit rules define the possible paths ahead of time. I use *Agent-directed*
for a system where the Agent selects the next allowed action at runtime, using
the results it has observed so far.

That is not a universal naming standard. *Workflow* can also mean the whole
sequence of work, including work performed by an Agent. The qualifiers matter
more than the label.

## The difference appears when the normal case stops being normal

Consider a customer asking for a refund.

For an ordinary request, the steps may already be known: find the order, check
the purchase date and product category, apply the refund policy, then prepare
the allowed response or route an exception. Code can express those branches
clearly. An LLM might extract the customer's reason or draft a friendly reply,
but the workflow still decides which step runs next.

Now imagine an unusual case. The order was partly delivered, the payment shows
two statuses, and the customer's message refers to a promise made in an older
conversation. The useful next step is no longer obvious. A support Agent could
choose whether to inspect order history, payment status, policy documents, or
conversation history—and let each result change its next move.

OpenAI's current agent guide names refund approval as a customer-service task
where exceptions and context-sensitive judgment can make deterministic rules
hard to maintain.
[The guide recommends Agents where traditional rule-based approaches fall short.](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/)

### Two ways to handle the same refund request

Both alternatives start with the same refund request and end behind the same
kind of approval boundary. The diagrams are separate because they describe two
alternative designs, not a system that chooses between architectures at
runtime. The diagrams sit side by side when the article has room for both.
In a narrower column, they stack in reading order.

<div class="agent101-flow-comparison" markdown="1">

<div class="agent101-flow-panel" markdown="1">

#### Deterministic workflow

```mermaid
flowchart TB
    %% visual-id: deterministic-refund-workflow
    accTitle: Deterministic workflow for a refund request
    accDescr: The workflow retrieves the order and checks purchase date and product category. A diamond asks whether the written policy allows a refund. Yes leads to preparing the permitted refund; no or unclear leads to an exception route. Both paths join validation or approval before the system returns control or executes the approved action.
    request[Refund request] --> retrieve[Retrieve order]
    retrieve --> fields[Check purchase date and product category]
    fields --> policy{Does the written policy allow a refund?}
    policy -->|Yes| prepare[Prepare the permitted refund]
    policy -->|No or unclear| exception[Route the exception]
    prepare --> validate[Validate and obtain approval when required]
    exception --> validate
    validate --> result[Execute the approved action or return control]
```

</div>

<div class="agent101-flow-panel" markdown="1">

#### Agent-directed process

```mermaid
flowchart TB
    %% visual-id: agent-directed-refund-process
    accTitle: Agent-directed investigation for a refund request
    accDescr: The Agent receives a refund request, an investigation goal, and limits. At runtime it chooses among order history, payment status, policy document, and prior conversation, then inspects the selected source and records the result. It decides whether there is enough evidence. If not, it selects another source; if yes, it recommends a resolution. Validation or approval remains before the outcome.
    request[Refund request] --> goal[Receive investigation goal and limits]
    goal --> choose{Which allowed source should be checked next?}
    choose -->|Order history, payment, policy, or prior conversation| inspect[Inspect the selected source and record the result]
    inspect --> enough{Is there enough evidence to recommend a resolution?}
    enough -->|No| choose
    enough -->|Yes| recommend[Recommend a resolution]
    recommend --> validate[Validate and obtain approval when required]
    validate --> result[Execute the approved action or return control]
```

</div>
</div>

In the workflow, the written policy defines the branch in advance. In the
Agent process, the Agent chooses among order history, payment status, policy
documents, and prior conversation, then uses the result to decide whether to
investigate further. Validation or approval controls whether a refund is
executed. Room to investigate does not grant unchecked authority to move money.

## A workflow can use an LLM and remain a workflow

This is the detail I want to keep visible.

Suppose a support pipeline does this every time:

1. use an LLM to classify the request;
2. send refund requests to the refund branch;
3. use an LLM to summarize the customer's message;
4. apply policy rules; and
5. draft a response.

The model may produce variable text, but the control path is still predefined.
Microsoft's current agentic-application guidance describes the same boundary:
in a deterministic workflow, an LLM may do work inside a step while code owns
the sequence, branching, parallelism, and error handling.
[Its contrasting Agent loop lets the LLM choose tools, order, and completion at runtime.](https://learn.microsoft.com/en-us/azure/durable-task/sdks/durable-agents-patterns)

So neither “contains an LLM” nor “has several steps” is enough to identify an
Agent. Even loops and retries can be completely deterministic when code defines
their conditions.

## Adaptability has a price

A workflow is often the better design when the cases are stable, the decision
rules are known, and people need to inspect exactly why a path ran. Its routing
logic is usually easier to test and audit, and its cost and latency are usually
easier to estimate.

An Agent becomes useful when the task is open-ended and intermediate evidence
should change which capability runs next. That flexibility also introduces
more variable behavior, potentially additional model calls, harder debugging, and new ways
to stop too early or wander too long.

Google's current architecture guidance recommends considering non-Agent designs
for predictable or highly structured work, especially when latency and
inference cost matter.
[Its design questions begin with whether the task can be completed through predefined steps.](https://docs.cloud.google.com/architecture/choose-design-pattern-agentic-ai-system/)

My plain-language rule is now:

> **Use a workflow when you can safely describe the path. Use an Agent when you
> cannot predict the path, but you can bound the choices and judge the result.**

<!-- lesson-layer: advanced -->

## Control flow is the technical boundary

*Control flow* means the rule that determines which step runs next. Looking at
that responsibility is more reliable than counting prompts, tools, branches,
or model calls.

<!-- visual-id: workflow-agent-control-comparison -->
| System property | Deterministic workflow | Agent-directed process |
|---|---|---|
| Owner of the next step | Code and explicit rules | The Agent, within instructions and allowed actions |
| Role of an LLM | Perform one or more predefined steps | Interpret state and select the next action or finish |
| Paths | Enumerated at design time | Chosen at runtime from observations |
| Control-path predictability | Possible branches and routing rules are predefined; variable step outputs can still select different branches | The action path itself is selected at runtime and may vary |
| Typical failure | Missing rule, bad branch, or unhandled exception | Wrong tool choice, weak evidence, premature stop, or unproductive loop |
| Best fit | Stable work with known decisions and strong audit needs | Open-ended work where useful steps cannot be fully predicted |

The table does not mean every output from a workflow is deterministic. If one
step calls an LLM, that step may still vary and may select a different branch.
What is predefined is the surrounding topology: which branches exist, what
conditions can trigger them, which checks must run, and where exceptions can
go.

The reverse qualification also matters. An Agent-directed process still
depends on deterministic code to execute tools, enforce hard limits, persist
state, and return control. “Agent-directed” describes task-level choice, not a
system made entirely of model decisions.

## Hybrid is often the actual design

The refund example becomes more credible when responsibilities are divided:

1. A deterministic workflow validates the request and gathers required IDs.
2. An Agent investigates only the ambiguous evidence and recommends a result.
3. Deterministic checks validate the recommendation against policy and data.
4. A person approves or overrides a high-impact exception.
5. A workflow executes the transaction and records the outcome.

Microsoft's current Agent design framework recommends deterministic flows for
policy-driven, high-impact, or irreversible processes, while describing Agents
that prepare context and recommendations for human approval.
[It explicitly warns against both over-structuring and under-structuring the work.](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/agent-design-canvas-framework)

This is not a reluctant compromise. It assigns each kind of control to the
place where it is strongest. The workflow protects known invariants; the Agent
spends its flexibility on the part that resists a useful decision tree.

It also explains why product diagrams can be confusing. An Agent may be one
step inside a larger workflow. An Agent may call a deterministic workflow as a
tool. A workflow may even invoke several Agents in a fixed order. The whole
product cannot always be placed into one box; each control boundary can.

## Three questions before adding agency

I now test a design in this order:

1. **Can we safely enumerate the steps and branches?** If yes, start with a
   workflow. An LLM can still help inside a suitable step.
2. **Should new evidence change which action happens next in ways we cannot
   reasonably enumerate?** If yes, an Agent may earn its extra flexibility.
3. **Can we verify the outcome and limit the available actions?** If no, the
   answer is not “more autonomy.” The task is not ready for independent action.

Anthropic's influential 2024 formulation uses almost the same architectural
line: workflows follow predefined code paths, while Agents dynamically direct
their processes and tools. Its page now warns that the tooling landscape has
changed, so I use it only for that stable concept, not current implementation
advice.
[The article also recommends adding complexity only when simpler approaches fall short.](https://www.anthropic.com/research/building-effective-agents)

The reusable note is short:

> **Make the path deterministic where you know it. Spend Agent choice only on
> the uncertainty that earns it.**

## References

- Microsoft Learn,
  [“Agentic application patterns”](https://learn.microsoft.com/en-us/azure/durable-task/sdks/durable-agents-patterns),
  updated 2026-05-05; accessed 2026-11-27.
- OpenAI,
  [“A practical guide to building agents”](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/),
  published 2026-01-15; accessed 2026-11-27.
- Google Cloud,
  [“Choose a design pattern for your agentic AI system”](https://docs.cloud.google.com/architecture/choose-design-pattern-agentic-ai-system/),
  last reviewed 2026-11-13; accessed 2026-11-27.
- Microsoft Learn,
  [“Use the agent design framework”](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/agent-design-canvas-framework),
  updated 2026-02-24; accessed 2026-11-27.
- Anthropic,
  [“Building effective agents”](https://www.anthropic.com/research/building-effective-agents),
  published 2024-12-19; accessed 2026-11-27.
