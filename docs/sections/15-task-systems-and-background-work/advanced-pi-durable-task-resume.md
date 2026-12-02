# 15. (Optional) How Pi Durable Resumes a Task

*Uncle Jack's Agent Notes · Pi Durable `v1.7.0` · Source checked 2026-12-02 · About 6 minutes*

Pi's repository includes an experimental package called `@earendil-works/pi-durable`. This note follows one small example from its README: a reminder that waits until a chosen time and then sends a notification. It is a source study of Pi Durable `v1.7.0`, not a claim about how every Pi application works. The package warns that its API can change without notice between releases. ([Pi Durable README at `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/durable/README.md?plain=1#L1-L5))

<!-- lesson-layer: plain -->

## The task does not have to keep running while it waits

The README's example separates a reminder into two phases. The first phase waits until a deadline. The second sends the reminder. In between, the task saves where it should continue, then stops running code.

That pause is the detail I wanted to understand. A background task does not have to be a process sitting in a loop and checking the clock. Pi Durable can store a sleeping state and a checkpoint—here, the instruction to continue with the `deliver` phase. Once that sleep has been stored, the task holds no active invocation while it waits. ([Pi Durable README, “Sleeping and Waking Up,” `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/durable/README.md?plain=1#L140-L164))

If the process goes away, the saved state only helps if the next process opens the same persistent storage. The README says `MemoryStorage` keeps data in memory; it points to SQLite or JSONL storage for keeping conversations across restarts. The storage choice is part of the recovery promise. ([Pi Durable README, “Persist and Resume”](https://github.com/earendil-works/pi/blob/v1.7.0/packages/durable/README.md?plain=1#L115-L127); [“Storage”](https://github.com/earendil-works/pi/blob/v1.7.0/packages/durable/README.md?plain=1#L1020-L1028))

The sequence below follows that documented path. It is not a report of a reminder I ran: the sample's `notify()` function belongs to the host application, and the README does not define how that host delivers notifications.

```mermaid
sequenceDiagram
    %% visual-id: pi-durable-reminder-resume
    accTitle: Pi Durable saves a sleeping task and resumes it in a later process
    accDescr: The host app starts a reminder. The Pi task runner saves its sleeping state, deadline, and deliver checkpoint to persistent storage. That task run ends, so the process may stop while no code runs during sleep. A later process opens the same storage and resumes the runner. The runner waits for the deadline and invokes deliver. The host app provides the notification function, then the runner saves the completed outcome.
    participant Host as Host app
    participant Store as Saved state
    participant Runner as Pi runner
    Note over Host: First process
    Host->>Runner: Start
    Runner->>Store: Save wait + checkpoint
    Note over Runner,Store: Run ends. No code runs while sleeping.
    Note over Host: Later process starts
    Host->>Store: Open session
    Host->>Runner: Resume
    Runner->>Runner: Wait, run deliver
    Runner->>Host: notify()
    Runner->>Store: Save completion
```

The parent chapter's distinction still applies: the task is sleeping in the background, and its saved checkpoint makes recovery possible. Pi's implementation gives those ideas concrete names; it does not make every task system work this way.

<!-- lesson-layer: advanced -->

## What Pi stores at the pause

Pi Durable calls a task a durable state machine. In the Reminder example, the `wait` phase calls `runtime.sleepUntil(...)` with a deadline and a checkpoint whose phase is `deliver`. Pi records the sleep and checkpoint together. The phase finishes when that sleep is stored; the task does not keep a running function alive until the deadline.

This boundary matters because a phase can restart from its beginning after a process restart. The README says work after a wait belongs in the next phase, and the next phase should get what it needs through the checkpoint. That is why `deliver` is a separate step instead of code placed after the wait inside `wait`. ([Pi Durable README, “Sleeping and Waking Up,” `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/durable/README.md?plain=1#L140-L164))

The checkpoint is not the reminder's final result. It records where the task should continue. After restart, the host opens the same SQLite or JSONL session and calls `harness.resume()` on Pi Durable's task runner, the object that coordinates task execution and scheduling. Pi's scheduler enables task scheduling and makes sleeping tasks whose deadlines are due runnable. If the deadline is still in the future, the scheduler waits for it; a host that replaces Pi's in-process timer must provide its own wake mechanism. ([Pi Durable scheduler at `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/durable/src/harness/scheduler.ts#L525-L534); [persist and resume](https://github.com/earendil-works/pi/blob/v1.7.0/packages/durable/README.md?plain=1#L115-L127); [timer and host wakeup](https://github.com/earendil-works/pi/blob/v1.7.0/packages/durable/README.md?plain=1#L164-L166))

This is still only one package's design. A persistent file does not guarantee that a host will wake on time, and `MemoryStorage` cannot preserve task state across a process restart. Pi's documentation shows the task mechanism and storage options; the host remains responsible for using the right storage and waking the Harness when its environment requires it. ([Pi Durable README, storage backends at `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/durable/README.md?plain=1#L1020-L1028))

## A saved checkpoint does not make notification exactly once

The example's `deliver` phase awaits `notify(text)` and then commits a terminal `completed` outcome. The same README says a phase starts from its top after a restart. From those two facts, I can see a possible failure window: the host notification could succeed, then the process could stop before the completion commit is stored. When the task resumes, `deliver` may call the notifier again.

That is an inference from the documented operation order, not an observed Pi failure. The example does not promise exactly-once notification delivery. A real host would need its own policy for duplicate effects, such as making notification requests safe to retry or recognizing a delivery ID. This is the same reason the parent chapter warns that retries can repeat actions. ([Pi Durable README, `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/durable/README.md?plain=1#L140-L164); [Chapter 15: Retries can repeat actions](index.md))

The useful reading habit is to ask three questions when a framework says it can resume a task: **What state is saved? What wakes the saved work? Which effects could happen again before the next saved checkpoint?** Pi Durable `v1.7.0` gives one inspectable answer, while its experimental status and host responsibilities mark the limits of that answer.

## References

- Pi, [`@earendil-works/pi-durable` README at `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/durable/README.md), checked 2026-12-02.
- Pi, [task scheduler source at `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/durable/src/harness/scheduler.ts), checked 2026-12-02.
