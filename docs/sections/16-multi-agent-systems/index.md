# Multi-Agent Systems

*Uncle Jack's Agent Notes · Updated 2026-12-02 · About 8 minutes*

**A team of Agents is useful only when the work between them is designed.** More workers can divide a task, but someone still has to make their results fit together and check what the team is going to deliver.

<!-- lesson-layer: plain -->

## Three job listings, one useful comparison

Northstar Books is comparing three job listings I saved. Two are from the same employer. One worker notices a detail in that employer's hiring information that changes how the word “flexible” should be read in a listing another worker is reviewing.

If that discovery stays in the first worker's notes, the final comparison may show two conflicting schedules without explaining why. The worker needs to share the source-backed finding; the other worker may need to revisit its interpretation; and whoever prepares the comparison must decide how the evidence should appear. The system is coordinating when information from one piece of work can change another piece.

That is the useful idea behind a **multi-agent system**: several Agents contribute toward one outcome, and the system defines how their findings or shared information affect one another. The number of workers is less important than the connections between their work. Some tasks can stay separate. Others need a way to pass along discoveries, update earlier conclusions, and reconcile disagreements.

The example uses invented listings and workers. It is a design sketch, not a live run or a claim that a team is faster or more accurate. A shared result format still helps: each worker should record the schedule, the exact wording or source that supports it, and “not stated” when the source is silent. A named integrator can then see where two findings disagree and check the original source before producing one comparison.

## When coordination earns its keep

If each listing can be checked without learning anything from the others, separate workers may save a long serial review. But if a new discovery changes how another listing should be read, isolated assignments are not enough: the system needs a path for that discovery to reach the right worker and for the updated result to reach the final comparison.

Sometimes one Agent can do the work in sequence with less effort. A task with one short listing may not need a team. A chain of tightly connected steps can also be harder to divide than it first appears. More workers create more requests and more results to reconcile. And if two workers agree because they relied on the same mistaken wording, their agreement is not independent proof.

Before adding workers, I ask: Which findings could change someone else's work? How will those updates reach them? Who will resolve conflicting evidence? If the system has no clear answer, it may be easier to keep the work with one Agent.

<!-- lesson-layer: advanced -->

## Coordination has more than one shape

Chapter 14 followed one parent Agent delegating a bounded task to a subagent and checking its return. Here I am looking at the larger arrangement: how multiple contributions move through a system and who owns the final result. A subagent can be one worker in that system, but the system-level questions remain even when workers are not parent and child.

One common arrangement is **coordinator-led**: a central worker assigns pieces, passes along relevant discoveries, and gathers updated results. Another is a **shared-workspace** arrangement: workers can read or update a common place, and may use one another’s findings. These are useful descriptions of design choices, not an exhaustive list of formal categories.

<!-- visual-id: multi-agent-coordination-patterns -->
| Design question | Coordinator-led | Shared workspace |
| --- | --- | --- |
| Information path | A coordinator routes updates | Workers share a common space |
| Integration owner | A named coordinator | Must be assigned explicitly |
| Main risk | Bottleneck; an update may be missed | Findings may conflict or go stale |

The table compares responsibilities, not which design is better. A coordinator can make ownership easy to see and route an update to a specific worker. A shared workspace can make findings available to several workers when one discovery may change what others should inspect. It also makes it important to decide who resolves conflicts and whether workers are reading the latest information.

The original AutoGen paper describes applications in which customizable Agents converse and combine model calls, tools, or human input. That is one example of agents exchanging work; this chapter uses the broader phrase multi-agent system for several Agents whose contributions are coordinated toward one outcome. ([AutoGen, 2023](https://arxiv.org/abs/2308.08155).)

Anthropic’s 2025 account of its research system describes a lead Agent assigning different research directions to specialist Agents, then combining their findings. The authors also explain that this approach fits tasks with separable directions better than tasks with shared context or many dependencies. That is a report about one system and its task mix, not a guarantee that parallel Agents improve every research task. ([Anthropic, “How we built our multi-agent research system,” 2025](https://www.anthropic.com/research/multi-agent-research-system).)

## Agreement is not the same as independent evidence

If several Agents return the same answer, it is tempting to count that as confirmation. But if they received the same source, similar instructions, and similar model behavior, they may repeat one another’s mistake. Anthropic’s 2026 experiments describe cases where Agents with similar setups produced similar behaviors; the report also found that assigning roles or a CEO-like hierarchy did not by itself make a shared coding task coordinate well. These are bounded observations from the company’s experiments, not a rule that every multi-agent team will fail. ([Anthropic, “Patterns and problems in emerging multiagent systems,” 2026](https://www.anthropic.com/research/multiagent-systems).)

The practical lesson is to inspect what each contribution is based on. In Northstar, the coordinator should be able to trace a requirement back to the wording in its listing. If two workers both claim that a schedule is flexible, but both inferred it from the same vague phrase, their agreement does not make the claim stronger. A source check is more useful than a vote.

Research on multi-agent coordination tests several arrangements, including star, chain, tree, and graph structures. These are ways to organize communication, not a ranking that applies to every task; benchmark results depend on the tested models, tasks, and measures. ([MultiAgentBench, 2025](https://arxiv.org/abs/2503.01935).) The central design question stays concrete: what needs to be shared, when, and by whom?

## A team needs an integration plan

Before adding Agents, write down the assignment boundary, the expected result, the evidence each result should carry, and who will combine incomplete or conflicting findings. Also decide what would count as enough work to stop. These choices help show whether coordination is buying something useful or just producing more output to review.

Multi-agent systems are not simply several Agents doing the same task. They are systems that divide work, exchange results or shared state, and take responsibility for one combined outcome. Parallel work can help when its parts are distinct. When the pieces depend on each other, or when nobody owns integration, the extra coordination may outweigh the benefit.

## References

- AutoGen authors, [AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation](https://arxiv.org/abs/2308.08155), 2023; checked 2026-12-02.
- Anthropic, [How we built our multi-agent research system](https://www.anthropic.com/research/multi-agent-research-system), 2025; checked 2026-12-02.
- Anthropic, [Patterns and problems in emerging multiagent systems](https://www.anthropic.com/research/multiagent-systems), 2026; checked 2026-12-02.
- MultiAgentBench authors, [MultiAgentBench: Evaluating the Collaboration and Competition of LLM Agents](https://arxiv.org/abs/2503.01935), 2025; checked 2026-12-02.
