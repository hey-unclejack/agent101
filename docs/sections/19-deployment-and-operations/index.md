# 19. Deployment and Operations

*Uncle Jack's Agent Notes · Sources checked 2026-12-02 · About 7 minutes*

**A live Agent can fail without anyone noticing—and the people relying on it may pay the price.** Launching means deciding how many people see it, what evidence would let me expand access, and who can stop it when that evidence turns bad.

<!-- lesson-layer: plain -->

## The first real users change the question

Northstar Books has a job-search Agent that can look for roles and summarize their requirements. In a demo, an incorrect detail is something the team can fix before showing it again. If a job seeker relies on that same answer to decide where to apply, the mistake has consequences outside the demo.

That changes what I need to plan. I still want to know whether the Agent meets its intended task, as Chapter 18 explains. But I also need to know how it behaves with real requests, whether the service stays usable, and what the team will do if something goes wrong.

**Deployment** is the decision to make a version available to users. **Operations** is the work of keeping that service useful and recoverable after launch. Neither is a final checkbox. An Agent can change around the model, its tools, its instructions, the data it can reach, or the service that hosts it. A change can affect users even if the application code barely changed.

## Start with a small audience

It is tempting to turn a successful demo into a public launch. But a demo does not show how a system behaves across a wider range of real requests, nor how it handles a busy service or an unavailable dependency.

Northstar could start with staff, then invite a small group of job seekers, and only later make the Agent available more broadly. At each step, the team gets a chance to notice problems while fewer people are relying on the new version. This is the idea behind a **staged rollout**: release a change in limited steps and observe what happens before expanding it. Google SRE describes this pattern for service launches, with checks between stages and rollback when a release fails validation. ([Google SRE, “Deployment Strategies for Product Launches”](https://sre.google/sre-book/reliable-product-launches/), checked 2026-12-02.)

The important part is not choosing a magic percentage or waiting a fixed number of hours. The useful question is: **what must we see before we expose the next group of people?** A small pilot with no one watching it is not a safe rollout. Each stage needs a person who can review the evidence and an agreed action if it looks wrong.

For Northstar, that might mean checking whether results match the user's location and schedule, whether the Agent marks missing job details as unknown, whether people can get a response in a reasonable time, and whether someone is available to handle a report. These are examples to discuss with users and operators; the project must choose its own conditions. There is no universal number that proves every Agent is ready.

## Make “stop” a real option

Suppose the limited group begins reporting that the Agent describes job schedules that the listings never stated. The team should not wait for a full technical diagnosis before reducing the risk to users. It can stop expanding access, turn off the new version, or return to the last version that behaved acceptably. While the issue is investigated, people may need a clear message or a human alternative.

This is why the release plan should answer three simple questions before launch:

- **What are we watching?** Choose signals that reflect whether the service works for the people using it.
- **Who is responsible for checking them?** A signal without an owner can be missed.
- **What will that person do if it crosses a line?** Decide how to pause or restore service, and what users should do meanwhile.

Deployment lowers risk when it limits exposure. Operations lower risk when someone can notice and respond. A rollback is not a failure of the release process; it is one of the ways the process protects users.

<!-- lesson-layer: advanced -->

## A release gate is a decision, not a score

Chapter 18 distinguishes an evaluation of defined cases from evidence about one particular run. A deployment decision can use both, but neither gives an automatic “safe to launch” answer. Evaluation can reveal whether the Agent met agreed expectations on representative requests. Operational signals can reveal whether users can reach it, whether responses are slow or failing, or whether reports of harmful behavior are increasing.

Before each stage, the team can write a small release gate: what evidence to review, who reviews it, and what choices are available. The criteria should match the service. A job-search Agent might need a different gate from an Agent that drafts insurance claims or controls equipment. Google SRE likewise recommends defining service objectives from the user's perspective and supervising rollouts; if unexpected behavior appears, it recommends restoring the prior state first and diagnosing afterward. ([Google SRE, “Production Services Best Practices”](https://sre.google/sre-book/service-best-practices/), checked 2026-12-02.)

The diagram shows one possible shape. “Evidence reviewed” is deliberately not a numeric threshold: Northstar's operators would need to set and justify actual criteria for their users and risks. Each transition forward is a deliberate review. If a gate fails or an unexpected problem appears, the team can pause the new version; if a prior version is available, it can restore that version. These are separate outcomes, and the right response depends on the service.

```mermaid
stateDiagram-v2
    %% visual-id: staged-agent-release
    accTitle: Staged release states for an Agent service
    accDescr: A new release begins in an internal pilot. After its agreed user and service evidence is reviewed, it may move to a limited release. After that stage's evidence is reviewed, it may move to broad availability. From every live stage, either unexpected behavior or a failed review gate can pause the new version. If an earlier version is available, the team can restore it as a separate recovery outcome. After investigation and corrective work, a new candidate may enter another internal pilot. The diagram does not define universal numeric thresholds.
    [*] --> InternalPilot: release candidate prepared
    InternalPilot --> LimitedRelease: evidence reviewed and owner approves
    LimitedRelease --> BroadAvailability: evidence reviewed and owner approves
    InternalPilot --> Paused: serious issue or failed gate
    LimitedRelease --> Paused: unexpected behavior or failed gate
    BroadAvailability --> Paused: harmful behavior or service failure
    InternalPilot --> PreviousVersion: restore earlier version if available
    LimitedRelease --> PreviousVersion: restore earlier version if available
    BroadAvailability --> PreviousVersion: restore earlier version if available
    Paused --> InternalPilot: corrected candidate enters review
    PreviousVersion --> InternalPilot: corrected candidate enters review
```

This is a pattern, not a required three-stage checklist. A low-risk internal helper may need fewer steps. A service affecting important decisions may need more review, a slower rollout, or a human fallback for longer. The operator should be able to explain why the chosen stage size and evidence fit the consequences of failure.

## Watch the service people experience

An Agent has ordinary service dependencies and behavior specific to the task. A concise operational view can connect each concern to a signal and a response:

| Concern | What an operator might notice | Possible response |
| --- | --- | --- |
| The Agent stops returning useful job matches | Users report that results ignore stated location or schedule | Pause expansion; inspect examples and the relevant run evidence |
| A dependency is unavailable | Search results or model requests fail repeatedly | Tell users what is unavailable; use a safe fallback or pause the affected feature |
| Responses become too slow | More users leave before receiving a result | Reduce load or pause the release while the team investigates |
| Usage or cost grows unexpectedly | Spend alerts or usage records rise faster than expected | Check whether traffic or repeated work changed; apply a limit only after considering its user impact |

These are possible signals, not requirements for every system. A count of successful requests alone may hide answers that ignore user constraints. Conversely, a handful of unusual answers does not automatically establish a broad failure. Operators need enough context to judge what changed, while collecting only data they have a reason to retain.

Some controls are specific to the provider. For example, OpenAI currently documents separate staging and production projects, project access controls, rate limits, usage alerts, and hard spend limits. Its documentation warns that a hard spend limit can interrupt production requests and that enforcement may not be instantaneous. Those controls can help a team manage provider usage, but they do not replace service-level decisions or user support. ([OpenAI, “Production best practices”](https://developers.openai.com/api/docs/guides/production-best-practices); [OpenAI, “Spend limits”](https://developers.openai.com/api/docs/guides/spend-limits), checked 2026-12-02.)

## After the incident, improve the operation

When an incident happens, restoring a safe service is only the first part of the work. The team also needs to understand what happened, whether users were affected, and what would make a similar failure easier to notice or contain next time.

NIST's Generative AI Profile recommends practices such as tracking reported errors and near misses, following incident response and recovery procedures, and conducting after-action reviews. It is risk-management guidance, not a substitute for local legal advice or an organization's own obligations. ([NIST AI 600-1, Generative AI Profile](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf), checked 2026-12-02.)

I find the operating loop easier to remember this way: **release a little, watch what users experience, expand only when the evidence supports it, and make it possible to stop.** Evaluation helps decide whether the Agent meets its intended behavior. Operations make sure the team can keep it useful when the real world does not follow the demo.

## References

- Google SRE, [Deployment Strategies for Product Launches](https://sre.google/sre-book/reliable-product-launches/), checked 2026-12-02.
- Google SRE, [Production Services Best Practices](https://sre.google/sre-book/service-best-practices/), checked 2026-12-02.
- NIST, [Artificial Intelligence Risk Management Framework: Generative Artificial Intelligence Profile (AI 600-1)](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf), checked 2026-12-02.
- OpenAI, [Production best practices](https://developers.openai.com/api/docs/guides/production-best-practices), checked 2026-12-02.
- OpenAI, [Spend limits](https://developers.openai.com/api/docs/guides/spend-limits), checked 2026-12-02.
