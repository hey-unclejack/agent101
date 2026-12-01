# Human-in-the-Loop

*Uncle Jack's Agent Notes · Updated 2026-12-02 · About 7 minutes*

**A human review step matters only if the person can still change what happens next.** Human-in-the-loop means a person is deliberately brought into a workflow to supply information, review or adjust a result, or decide whether an important action can proceed. This chapter focuses on one pattern: a person reviewing a pending action before it happens. A green “Approve” button alone does not make an Agent's work meaningfully supervised.

<!-- lesson-layer: plain -->

## Review while the action is still pending

Let's return to Northstar Books, the job-search assistant. I ask it to prepare an application for a saved role, then let me review the draft before it sends anything.

The posting lists the role and its experience requirements, but says nothing about working hours. Northstar knows I prefer daytime work. It drafts an application that says, “I understand this role offers daytime hours.” That sentence sounds plausible, but the posting does not support it.

If Northstar sends the application before showing me the draft, I can complain afterward, but the message has already reached the employer. A useful human handoff happens while the action is still pending. Northstar should show me the employer and role, the exact text it plans to send, and the uncertain detail that needs attention.

Then I need a real choice. I can approve this version, ask Northstar to remove the unsupported claim, or stop the submission. If I request a change, Northstar should prepare another draft and show me that new version before sending it. My first review did not cover words I had not yet seen.

<!-- visual-id: human-review-and-revision-loop -->
```mermaid
flowchart TD
    %% visual-id: human-review-and-revision-loop
    accTitle: A human reviews a proposed job application before it is sent
    accDescr: Northstar prepares an application and pauses before submission. It shows the destination, exact draft, known facts, and unknowns. The person can approve that version and submit it, stop without submitting, or request a change. A requested change returns to Northstar, which prepares a revised draft and presents it for review again.
    A[Prepare the application draft] --> B[Pause before submission]
    B --> C[Show recipient, draft, and unknowns]
    C --> D{What does the person choose?}
    D -- Approve this version --> E[Submit the reviewed version]
    D -- Request a change --> F[Send correction to Northstar]
    F --> G[Prepare a revised draft]
    G --> C
    D -- Stop --> H[End without submitting]
```

Read the diagram from top to bottom. The application does not go out while the person is reviewing it. A request to change the draft returns to Northstar; the revised version comes back for another review. Only the version the person approved reaches submission.

This is more than asking “May I continue?” It lets the person correct missing or mistaken information before it becomes an external action. Silence is not approval in this design: if no decision arrives, the application remains unsent.

## A review is not a guarantee

Human review is useful when a person's knowledge, authority, or judgment can change the next step. That might mean correcting a detail, supplying missing information, approving a draft, or stopping an action. I would not interrupt someone for every small step: a handoff should give the person a decision that can actually change the result.

And even a thoughtful reviewer can miss an error. Research on automation bias—the tendency to accept a computer's recommendation without checking it—finds that review quality depends on the task and the person doing the review. A 2025 systematic review covered 35 studies of human–AI decision-making; it also cautions that an explanation alone may not improve decision accuracy. These studies span different settings, so they do not measure this Northstar example or any one Agent approval screen. ([Romeo and Conti, 2025](https://doi.org/10.1007/s00146-025-02422-7).)

The point is not to put a person in front of every action. It is to choose a useful handoff, show what the person needs to judge, and make their answer change what the Agent does next.

<!-- lesson-layer: advanced -->

## What happens while the Agent waits?

In an Agent system, the model can propose an action, but the surrounding application can stop before the tool runs. The application presents the pending action to a person and receives a decision. It then either continues the run with that decision or ends without carrying out the action. This is the runtime shape behind the review flow: **pause, present, receive a response, then continue or stop.**

The exact implementation depends on the framework. In the OpenAI Agents SDK, a tool can require approval. A paused run returns an interruption and resumable state; the application approves or rejects the pending item and runs again from that state. ([OpenAI, “Guardrails and human review,” checked 2026-12-02](https://developers.openai.com/api/docs/guides/agents/guardrails-approvals).)

LangGraph documents another version of the same broad pattern. Its `interrupt` pauses graph execution and saves a checkpoint through a configured checkpointer—a component that stores workflow state so it can continue later. The application resumes by invoking the graph with a response and the same thread identifier. These are LangGraph-specific API and persistence details, not requirements every Agent must follow. ([LangGraph, “Interrupts,” checked 2026-12-02](https://langchain-ai.github.io/langgraph/concepts/human_in_the_loop/).)

NIST's AI Risk Management Framework describes transparency as information tailored to the person's role and stage in the process. For Northstar, I would show the recipient, exact application text, and source detail that does—or does not—support an important claim. “Submit application?” is too vague if the person cannot inspect which application or what it contains. If Northstar changes the draft after approval, the changed version should return for review. ([NIST AI RMF 1.0, checked 2026-12-02](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf).)

A review card should answer a few direct questions: **What will happen? Who or what will it affect? What exact text or data will be used? Which details are confirmed, and which are uncertain?** The reviewer should not have to reconstruct these details from an old conversation or guess what a broad “Continue” button means. Then give choices that match the task: approve this version, request a change or more information, or stop.

Keep the decision narrow. Approval to send one application should not silently authorize a different application, a follow-up email, or a later decision made on the person's behalf. A person should approve the action they can actually inspect. If the Agent changes the target or content after approval, pause again and show the new proposal.

Chapter 8 focused on the application's permission check before a tool handler runs. This chapter focused on the person-facing handoff: what to show, what responses to accept, and how feedback changes the pending work. Neither a permission check nor a human approval proves that the application is accurate. They serve different purposes, and the system still needs trustworthy information and a way to verify the action.

## References

- NIST, [Artificial Intelligence Risk Management Framework (AI RMF 1.0)](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf), pp. 13–15, 43–45; checked 2026-12-02.
- OpenAI, [Guardrails and human review](https://developers.openai.com/api/docs/guides/agents/guardrails-approvals), checked 2026-12-02.
- LangGraph, [Interrupts](https://langchain-ai.github.io/langgraph/concepts/human_in_the_loop/), checked 2026-12-02.
- Romeo and Conti, [“Exploring automation bias in human–AI collaboration: a review and implications for explainable AI”](https://doi.org/10.1007/s00146-025-02422-7), *AI & Society*, published 2025-07-03; checked 2026-12-02.
