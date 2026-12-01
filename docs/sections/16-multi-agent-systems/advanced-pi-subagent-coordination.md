# 16. (Optional) How Pi Coordinates Subagent Tasks

*Uncle Jack's Agent Notes · Pi `v1.7.0` · Source checked 2026-12-02 · About 8 minutes*

Pi's subagent example is useful for seeing a coordinator make different kinds of work fit together. The important distinction is simple: some tasks can start separately; others need a previous result before they can begin. The extension handles both patterns, but it does not make them the same kind of work.

<!-- lesson-layer: plain -->

## Two scouts, or scout then planner?

Pi's official example describes asking two `scout` agents to search different parts of a codebase at the same time: one looks for the models, another for the providers. It also describes a chain where `scout` first finds the read tool and `planner` then uses that result to suggest improvements. These are examples in Pi's README; I am not claiming I ran either workflow. ([Pi `v1.7.0` subagent example README](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/README.md#usage).)

The first pair has separate assignments. Neither scout needs the other's notes before starting. The chain has a dependency: the planner's task includes what the scout found. Running those tasks as if they were independent would give the planner no useful starting point.

In both cases, Pi keeps a coordinator in the middle. The parent Agent asks the `subagent` extension to run work and receives results back. Chapter 14 followed one child task across that handoff. Here I am looking at the next level: how the extension keeps track of several tasks and returns a useful account of what happened. The example is an extension, not built-in Pi core behavior. ([Pi `v1.7.0` example README](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/README.md#features).)

The general lesson is not “always run agents in parallel” or “always chain them.” It is to notice whether one task actually needs another's result. Parallel work can fit separate investigations; a chain fits work where a later step depends on what came before. In either case, the coordinator still has to collect the results and decide what to do with them.

<!-- lesson-layer: advanced -->

## The extension has three task modes

The README describes three shapes for a `subagent` call: one task, a list of parallel tasks, or a chain. The table summarizes what changes between them. ([Pi `v1.7.0` tool modes](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/README.md#tool-modes).)

<!-- visual-id: pi-subagent-coordination-modes -->
| Mode | Relationship between tasks | What the parent receives |
| --- | --- | --- |
| Single | One agent gets one task | One result or an error |
| Parallel | Separate tasks can run independently | Per-task status and result summaries; some may fail while others succeed |
| Chain | Steps run in order; a later task can receive the previous output | On success, the final response contains the last step's output; on failure, it reports the failed step and stops |

This table describes Pi `v1.7.0`'s extension. It is not a general taxonomy for every agent system. A shared workspace or peer-to-peer design could coordinate work differently.

In chain mode, the extension replaces `{previous}` in the next task with the prior agent's final text, then starts that step. If a step fails, it returns the failing step's information and stops instead of running later steps on missing input. On success, the tool response shown to the parent model contains the last step's final output; structured details keep the records for all steps. ([Pi `v1.7.0` chain execution](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L707-L765).)

Parallel mode has another job: keep the task identities straight while the work is still underway. The extension creates a `pending` result for each task, updates it as progress arrives, and changes its status when it finishes. In this version, it accepts at most 8 tasks and runs up to 4 concurrently. The worker pool stores each result at that task's original position, so the final summary follows the submitted task order even if tasks finish at different times. ([Pi `v1.7.0` limits](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L38-L42); [parallel state and result handling](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L768-L854); [concurrency-limited worker pool](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L262-L280).)

The parallel summary can report both completed and failed tasks. It does not require every child to succeed before returning the others' results. That leaves a decision for the parent: are the successful pieces enough to continue, should a failed task be retried, or is the whole result incomplete? The extension reports outcomes; it does not decide whether the larger task is solved. ([Pi `v1.7.0` parallel result assembly](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L814-L853); [README error handling](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/README.md#error-handling).)

## A coordinator must control what comes back

Pi caps each parallel task's summary at 50 KB. The README says fuller results remain in tool details, and that up to 8 tasks can mean about 400 KB of per-task output in total. Those are limits in this release, not recommended defaults for every system. A smaller summary can protect the parent's context, but the parent must know when it is seeing a shortened view. ([Pi `v1.7.0` output display and limits](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/README.md#output-display); [output truncation and result assembly](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L223-L231).)

There is another accounting detail: the README says child usage is visible in the task details but is not added to the calling session's usage total. If someone checks only the parent's total, it may not represent all the work spawned by the extension. This example makes per-child usage visible, but a separate counter is not the same thing as a complete system-wide cost report. ([Pi `v1.7.0` limitations](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/README.md#limitations).)

I read the design as a coordinator-led system: the parent chooses tasks, the extension tracks their state and bounds their outputs, then the parent receives results to inspect. The extension does not show agents negotiating directly in a shared workspace. Its parallel tasks are independent runs, and its chain passes output along a defined sequence. That makes Pi a useful case study for one way to coordinate work—not evidence that every multi-agent system should use a central coordinator.

The part worth carrying forward is the separation of responsibilities: the extension organizes the runs; the parent remains responsible for integrating their findings into an answer. A list of successful statuses is not a correctness check, and a returned summary is not the same as a verified final result.

## References

- Pi, [Subagent Example README at `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/README.md), checked 2026-12-02.
- Pi, [Subagent extension source at `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts), checked 2026-12-02.
