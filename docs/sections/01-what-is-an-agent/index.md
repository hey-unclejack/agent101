# What Is an Agent?

[繁體中文版](index_zh.md)

*Uncle Jack's Agent Notes · Updated 2026-11-27 · About 7 minutes*

<!-- lesson-layer: plain -->

## Start with the ending

Here is the shortest definition I know that still helps:

> An AI agent is a bounded software system that works toward a goal by choosing
> actions, observing results, and using those results to decide what to do next—or
> when to stop.

The important word is not *AI*. It is *system*.

A chat response can be useful without being an agent. What makes the agent idea
different is that the work does not necessarily end after one answer. The system
can take an action, see what happened, and let that new evidence change the next
step.

This is a working definition, not an official certification. The word *agent*
is used loosely across products and research. I use it when the label reveals an
observable pattern instead of merely making a feature sound impressive.

## I noticed the pattern in two very different jobs

Consider a source-heavy research request. OpenAI describes **Deep research** as
a research agent that scans many sources, synthesizes what it finds, and returns
a structured report with citations. The person provides a research goal; the
system performs a series of research actions; the report gives the person
evidence to inspect. That is more than producing an isolated paragraph.
[OpenAI documents the current product behavior here.](https://academy.openai.com/public/clubs/work-users-ynjqu/resources/deep-research)

Now consider software work. Anthropic studied roughly 400,000 interactive
**Claude Code** sessions from 2025-10 through 2026-04. In a typical session,
people made about 70% of the planning decisions—what to do—while Claude made
about 80% of the execution decisions—how to do it. Actions included reading and
editing files and running commands; verifiable signals included tests and Git
activity. This is vendor-produced observational research, not proof about every
coding agent, but it makes the division of work unusually visible.
[Anthropic publishes the method and limitations.](https://www.anthropic.com/research/claude-code-expertise)

Research and coding barely resemble each other, yet both examples have the same
shape:

- a person gives the system a goal;
- the system has more than one possible next action;
- it acts in an information or working environment;
- the environment returns a result;
- that result can affect what happens next; and
- the system eventually finishes, fails safely, or returns control.

The products are not important here. The reusable idea is the feedback.

## The smallest loop worth remembering

```mermaid
flowchart TD
    %% visual-id: agent-decision-loop
    accTitle: A bounded agent decision loop
    accDescr: A goal and its limits lead to a permitted action and an observed result. The system then continues, finishes with evidence, or asks a human for help.
    goal[Goal and limits] --> choose[Choose a permitted action]
    choose --> act[Act in the environment]
    act --> observe[Observe the result]
    observe --> decide{What now?}
    decide -->|Continue| choose
    decide -->|Done| finish[Return an outcome with evidence]
    decide -->|Blocked or risky| human[Stop or ask a human]
```

Read downward until the decision, then notice the arrow returning to “Choose a
permitted action.” That return edge is the heart of the picture. An agent is not
simply producing more text; it is using what happened to choose the next move.

The other two branches matter just as much. A system that cannot recognize
completion may waste time forever. A system that cannot stop when blocked or
risky may turn a small error into a large one.

## More freedom is not the point

I used to read *agentic* as “more autonomous,” and *more autonomous* as “better.”
That shortcut does not survive contact with real work.

If every step is known in advance and the same rule works each time, ordinary
code is usually easier to predict, test, and operate. Microsoft's current
guidance makes the same distinction: structured, predictable work often fits
traditional automation, while agents are useful when the system must choose or
coordinate actions dynamically.
[The guidance also emphasizes defined permissions and human approval for higher-risk actions.](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ai-agents/executive-strategy)

So an agent needs boundaries as much as actions. Someone must decide what it may
access, which actions it may take, how much time or money it may spend, what
counts as success, and when a human must take over.

My margin note is now: **delegate a decision only when the system can observe
enough evidence to make that decision—and can stop safely when it cannot.**

<!-- lesson-layer: advanced -->

## Looking under the label

When a product calls itself an agent, I check six observable properties:

1. **Goal:** Is there a task and a recognizable definition of progress?
2. **Choice:** Can the system select a next action rather than only follow one
   fixed path?
3. **Observation:** Does an action return information about the environment?
4. **State:** Can a later decision use relevant earlier results?
5. **Control boundary:** Do permissions, budgets, and approvals limit actions?
6. **Termination:** Can the system finish, fail, or return control?

This is a diagnostic lens, not an industry standard. A small system choosing
between two safe actions and a coding agent changing an entire repository may
both fit the definition while carrying very different capability and risk.

<!-- visual-id: real-agent-patterns -->
| Observable property | Deep research | Claude Code |
|---|---|---|
| Goal | Answer a source-heavy research question | Complete a software or knowledge-work task |
| Action choice | Select research steps and sources | Select files, edits, commands, tests, or other execution steps |
| Observation | Information returned by consulted sources | Files, command results, tests, and repository state |
| Evidence of progress | A structured report with citations | Inspectable work such as tests or Git activity |
| Human boundary | The person frames the request and reviews the report | The person usually retains more planning than execution decisions |

The table does not claim that every run succeeds. It shows why two products can
share an agent pattern without sharing the same tools, environment, or risk.

## The model is only one part

An AI model may propose the next action, but it does not become an operational
agent by itself. Something around it must provide instructions, expose allowed
actions, execute them, return observations, retain relevant state, enforce
limits, and decide when control returns to a person.

That surrounding machinery is important enough to receive its own chapter
later. For now, keep the boundary simple: **the model helps choose; the system
controls what can actually happen.**

This also explains why two products using similar models can behave very
differently. Their actions, permissions, stored state, verification, and stop
conditions may be completely different.

## Seven questions to keep

The term *agent* predates LLM products by decades. A 1995 survey by Michael
Wooldridge and Nicholas Jennings already discussed agents as systems situated in
environments where actions have observable consequences. Today's products are
different, but that basic relationship remains useful.

When I meet the next “AI agent,” I will ask:

1. What goal did it actually receive?
2. Which actions can it choose?
3. What real result comes back after an action?
4. Which earlier results affect later decisions?
5. Who limits permissions, cost, time, and retries?
6. What evidence counts as done?
7. When must it stop and return control?

Concrete answers make *agent* a useful technical description. Missing answers
usually mean the label is hiding a one-shot model response, a fixed automation,
or an undefined risk. The next two notes—**LLM vs Agent** and **Agent vs
Workflow**—will separate those neighboring ideas.

## References

- Google for Developers,
  [“Machine Learning Glossary: Agentic”](https://developers.google.com/machine-learning/glossary/agent),
  accessed 2026-11-27.
- Microsoft,
  [“AI agent adoption strategy”](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ai-agents/executive-strategy),
  accessed 2026-11-27.
- OpenAI Academy,
  [“Deep research”](https://academy.openai.com/public/clubs/work-users-ynjqu/resources/deep-research),
  updated 2026-09-02; accessed 2026-11-27.
- Anthropic,
  [“Agentic coding and persistent returns to expertise”](https://www.anthropic.com/research/claude-code-expertise),
  published 2026-06-16; accessed 2026-11-27.
- Michael Wooldridge and Nicholas R. Jennings,
  [“Intelligent Agents: Theory and Practice”](https://doi.org/10.1017/S0269888900008122),
  *The Knowledge Engineering Review*, published in 1995
