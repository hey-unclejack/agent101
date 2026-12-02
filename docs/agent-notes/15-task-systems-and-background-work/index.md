# Task Systems and Background Work

*Uncle Jack's Agent Notes*

In this fictional Northstar Books scenario, I ask the app to compare several job listings I saved and prepare a report. It replies, “I’ll let you know when it’s ready.” That sounds simple. Then I wonder: what happens if I close the page? And what if the service restarts before the report is finished?

Those are two different questions. A task can continue after I leave without being able to recover its progress after a restart.

<!-- lesson-layer: plain -->

## A task needs to outlive the conversation

Some requests are quick: find one saved listing, summarize it, and show the answer. Others take longer. Northstar might need to compare a dozen listings, check which ones mention remote work, and prepare a report. The conversation that started the work may end first.

The application needs a way to say: “This work is still yours, and here is how to find out what happened.” It can give the request a task ID, a short reference the application uses to look up that particular piece of work. The user can then leave and return to its status or result.

That is the useful idea behind a **background task**: work continues without keeping the original request open. “Background” describes what happens to the interaction. By itself, it does not tell me whether the work survives a service restart.

## Leaving is not the same as recovering

Imagine Northstar accepts the report request and returns a task ID. I close my browser. If the work is still running somewhere, the task is in the background. But suppose the machine running it restarts and all it had was temporary progress in memory. The work may disappear, even though the application had let me leave.

To recover after a restart, a system needs to save enough information to continue or report what happened. That is often called **durability**. The saved information might include the task's status, what work has already completed, and where the eventual result will be stored. The exact details vary by system.

So there are two separate promises:

- **Background:** the original conversation or page does not need to stay open.
- **Durable:** the task's saved progress can survive some failures or restarts.

A product can provide one without the other. If I care about restart recovery, “it runs in the background” is not enough; I need to know what the system saves.

## What should happen while I am away?

The task should not become a mystery. Northstar can show that the report is running. If it needs me to choose whether to include salary estimates, it can pause and ask. When I return, I should see that it is waiting for my answer, not a vague “still working.”

The task might then finish, fail, or be canceled. Those outcomes should be clear too. A failed task is not the same as a successful one, and a canceled task should not quietly appear complete. Even “completed” means only that the system reached an end state. It does not prove the report is accurate; that requires checking the result.

```mermaid
stateDiagram-v2
    %% visual-id: background-task-lifecycle
    accTitle: An illustrative background task lifecycle
    accDescr: A task is submitted, starts running, and may pause for user input before running again. It can then complete, fail, or be canceled while running. The cancellation path is illustrative; real systems may allow cancellation from other states.
    direction TB
    [*] --> Queued: request accepted
    Queued --> Running: work starts
    Running --> Waiting: needs user input
    Waiting --> Running: user responds
    Running --> Completed: work ends
    Running --> Failed: cannot continue
    Running --> Canceled: cancel
    Completed --> [*]
    Failed --> [*]
    Canceled --> [*]
```

This is one useful way to picture a task, not a rule every product follows. The diagram shows cancellation from the running state; a real system may allow it in other states too. The important part is that the application tells me what is happening and how I can act on it. A task may not need a long-running system at all if it finishes within the original request; background work adds complexity and is useful only when the extra time matters.

<!-- lesson-layer: advanced -->

## What a task system has to keep track of

The Northstar example looks like a report request, but behind the page several responsibilities are separate:

1. **Identity:** a task ID connects the request, status, and eventual result.
2. **Execution:** some worker performs the work. It might be an Agent, a script, or another service; the task record is not the worker itself.
3. **State:** the system records whether the task is queued, running, waiting, or finished. A durable system also saves enough progress to recover after the failures it claims to handle.
4. **Outcome:** the result is saved or a useful failure is recorded, and the user has a way to retrieve it or hear that it is ready.

These are design responsibilities, not a required architecture. One product may use a provider's background API; another may run its own worker and persistent task store. A status page cannot tell me which recovery guarantee is implemented. I have to check what the system actually saves and what failures it can recover from.

For example, OpenAI's Responses API documents a background mode in which a request runs asynchronously. The caller stores the response ID and can retrieve or poll for the result, use a webhook, or cancel the request. This is one API's behavior, not a general background-task standard. Its documentation also describes retention and other details that may change, so I would re-check it before building around it. ([OpenAI, “Background mode,” checked 2026-12-02](https://developers.openai.com/api/docs/guides/background))

Durable execution systems address a different question: how can work continue after a worker goes away? Temporal describes saving an event history and replaying it when a worker restarts. It also distinguishes transient failures that may be retried from permanent failures that need another response. That illustrates a design option; it does not mean every background API persists and replays work this way. ([Temporal, “What is Durable Execution?,” checked 2026-12-02](https://docs.temporal.io/durable-execution))

## Retries can repeat actions

If Northstar retries a step after a temporary failure, it might safely repeat “read this saved listing.” But repeating “send this application” could submit it twice. The system must know which actions are safe to repeat, or check whether an action already happened before trying again.

This is why “retry until it works” is not a complete recovery plan. A retry can help with a temporary outage. It cannot fix a missing permission, a permanently unavailable listing, or an incorrect report. A useful system records the failure and gives the user a clear next step when automatic recovery is not appropriate.

The worker that does the work can be a subagent, as in the previous chapter, but that does not solve task tracking. The application still needs to connect the worker's progress to a task the user can find. Likewise, coordinating multiple agents is a separate subject; this chapter is about the lifecycle of the work itself.

My working rule: **if work can outlive the request, give it an identity and an honest outcome path. If it must survive a restart, save enough progress to support that promise.** And keep “finished” separate from “checked.”

## References

- OpenAI, [Background mode](https://developers.openai.com/api/docs/guides/background), checked 2026-12-02.
- Temporal, [What is Durable Execution?](https://docs.temporal.io/durable-execution), checked 2026-12-02.
