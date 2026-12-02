# 18. Evaluation and Observability

*Uncle Jack's Agent Notes · Sources checked 2026-12-02 · About 7 minutes*

**A plausible answer is not proof that an Agent did the right work.** I need two things to judge it: a clear way to check what success means, and enough evidence to see what happened during a particular run.

<!-- lesson-layer: plain -->

## The answer looked right. Was the work right?

Imagine Northstar Books asks its job-search Agent to find daytime, part-time design roles in Taipei. The Agent returns three listings in a tidy summary. One listing, however, never says what hours the job requires. If the Agent describes it as a daytime role anyway, the answer may still look convincing while missing an important part of the request.

I cannot tell from the final message alone whether the Agent searched for the right location, overlooked the missing schedule, or made an unsupported guess. That is why I separate two questions:

- **Evaluation:** Did the Agent meet the expectations for a defined set of requests?
- **Observability:** What happened during this particular attempt?

An evaluation starts with examples of the work the Agent should handle and clear expectations for each one. A trace is a connected record of the steps in one run. It might show a model request, a tool call, the result that came back, and the final answer. The trace helps me inspect the run; the evaluation criteria help me judge it.

<!-- visual-id: evaluation-observability-contrast -->
| | Evaluation | Observability |
| --- | --- | --- |
| The question | Did this version meet the expectations for these tasks? | What happened during this run? |
| The evidence | A set of requests and their grading criteria | A run record, such as its model and tool steps |
| The useful next move | Compare results after a change | Inspect a surprising result to understand the sequence |

The two belong together, but neither replaces the other. A trace can show that the Agent called a search tool and received a listing with no schedule. It cannot decide whether the Agent should have described that listing as a daytime role. An evaluation can mark that answer wrong, but without a useful trace I may not know where the mistake entered the process.

## When I need each one

Evaluation is useful before and after I change an Agent: I can reuse the same representative requests and check whether it still handles them as expected. It is also useful when I am still deciding what “good enough” means. Writing down the expectations often reveals that the request is too vague to grade fairly.

Observability is useful when I want to understand one actual attempt. A trace can help me follow the order of the model and tool steps, see what information was returned, and narrow down where an unexpected result appeared. It is evidence about the run, not an automatic explanation of why it happened.

There is a limit to both. An evaluation says something about the cases, criteria, and conditions I chose; it does not prove the Agent will succeed on every future request. A trace may be incomplete, and its contents can include private or sensitive information. In short: define success with evaluation, and use observability to understand the evidence from a run.

<!-- lesson-layer: advanced -->

## Decide what a successful run must show

For Northstar, “find good jobs” is too vague to grade consistently. I would first describe a few requests the Agent should handle and what evidence would count as a good result. These are test designs, not results from a completed Agent run:

| Example request | Check the final answer | Check the important work |
| --- | --- | --- |
| Find daytime, part-time design roles in Taipei | Each recommended role is in Taipei and the listing supports daytime hours, part-time employment, and design work. Each result links to its source. | The search request includes Taipei and design work; the Agent checks the returned listing details before describing a schedule |
| A listing does not say when the work takes place | The answer marks the schedule as unknown instead of guessing | The trace shows the Agent received no schedule information from that listing |
| A listing clearly says full-time | It is not presented as a part-time match | The returned listing details show the full-time condition that explains its exclusion |

A useful evaluation can check both the **outcome** and selected **actions**. For example, checking only whether the final answer contains a job title could miss that the Agent used the wrong search location. Checking only whether it called a search tool could miss that it recommended a listing that contradicted the user's schedule. The criteria should focus on the parts that matter to the task.

Some expectations are easy to check with a fixed rule, such as whether a result includes its source or whether a listing is explicitly marked full-time. More open-ended questions, such as whether a role is relevant to a person's experience, may need a written rubric and a person to review examples. A model can also apply a rubric, but its judgment can vary and should be compared with human judgments. Anthropic describes code-based, model-based, and human graders as complementary approaches, each with different trade-offs; no single grader is right for every criterion. ([Anthropic, “Demystifying evals for AI agents”](https://www.anthropic.com/research/demystifying-evals-for-ai-agents).)

## One run can produce a score and a trail

OpenTelemetry describes a **span** as one unit of work, and a **trace** as connected spans that show how related work fits together. For an Agent, this can help organize events such as a model request and a tool call. The OpenTelemetry GenAI conventions also describe Agent and tool spans, but mark those GenAI-specific conventions as `Development`; they are changing conventions, not a required format every Agent must use. ([OpenTelemetry, “Traces”](https://opentelemetry.io/docs/concepts/signals/traces/); [GenAI agent spans](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-agent-spans.md), checked 2026-12-02.)

The sequence below shows how one evaluation case can generate two kinds of evidence: a grader's result against the criteria, and a trace that a person can inspect when something looks wrong. The Northstar request and system steps are illustrative, not a captured run.

```mermaid
sequenceDiagram
    %% visual-id: eval-trace-feedback
    accTitle: An evaluation checks an Agent run and uses its trace to improve future tests
    accDescr: The maintainer selects a test case and criteria. For each case, the test set sends a request to the Agent runtime. The runtime emits model and tool events to a trace recorder and returns an answer. The grader checks the answer and selected actions against the criteria, then reports the result. If the result is unexpected, the maintainer inspects that run's trace and may add a verified, clearly specified failure case to the test set.
    actor Maintainer
    participant Cases as Evaluation set
    participant Agent as Agent runtime
    participant Trace as Trace recorder
    participant Grader
    Maintainer->>Cases: Select request and success criteria
    loop For each test case
        Cases->>Agent: Send the request
        Agent-->>Trace: Record model and tool events
        Agent-->>Grader: Return final answer
        Trace-->>Grader: Provide selected action evidence
        Grader-->>Maintainer: Report criterion results
        opt Result is unexpected
            Maintainer->>Trace: Inspect this run's sequence
            opt A clear failure case is verified
                Maintainer->>Cases: Add the case to the test set
            end
        end
    end
```

The trace helps me narrow down what to review: perhaps the Agent searched for Taipei but described a missing schedule as fact. After checking the case and its criteria, I can adjust the Agent, refine an ambiguous test, or add a new example that represents a real failure. Then I can run the same set again and compare the outcomes. OpenAI's current guide for evaluating Agent workflows describes a similar practical loop: inspect a trace, turn an observed failure into a repeatable case, and check those cases after a change. ([OpenAI, “Evaluate agent workflows”](https://developers.openai.com/api/docs/guides/agent-evals).)

This loop does not guarantee that every score is fair. The request, expected answer, or grading rule might itself be unclear. Anthropic recommends checking evaluation transcripts and grader behavior because an apparent Agent failure can come from an ambiguous task or a faulty grader. A score is only useful when the case and the check measure what matters. ([Anthropic, “Demystifying evals for AI agents”](https://www.anthropic.com/research/demystifying-evals-for-ai-agents).)

## Keep the record useful and limited

A trace can reveal details that should not be kept casually. Agent inputs and outputs may contain personal data or confidential material. OpenTelemetry's current GenAI conventions advise against recording prompts, instructions, inputs, and outputs by default; teams should opt in only when there is a justified need. Even when raw text is omitted, useful metadata can still include which step ran, whether it completed, and how long it took. ([OpenTelemetry, “Capturing instructions, inputs, and outputs”](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-spans.md#capturing-instructions-inputs-and-outputs), checked 2026-12-02.)

Operational numbers such as run duration, error counts, or tool-call counts can show that a system is slow or failing more often. They do not tell me whether the Agent's answer was relevant, supported by a source, or faithful to a user's constraints. And because model outputs can vary, one successful test run does not establish repeatable success; representative cases and their limits should stay visible. ([OpenAI, “Evaluation best practices”](https://developers.openai.com/api/docs/guides/evaluation-best-practices).)

The practical loop I keep is small: write down what a good result means, test representative requests, inspect a trace when a run surprises me, and update the test set only after I understand the failure. Evaluation gives me a repeatable question. Observability gives me evidence to investigate the answer.

## References

- OpenAI, [Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices), checked 2026-12-02.
- OpenAI, [Evaluate agent workflows](https://developers.openai.com/api/docs/guides/agent-evals), checked 2026-12-02.
- Anthropic, [Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents), checked 2026-12-02.
- OpenTelemetry, [Traces](https://opentelemetry.io/docs/concepts/signals/traces/), checked 2026-12-02.
- OpenTelemetry, [GenAI agent spans](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-agent-spans.md) and [GenAI span content capture](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-spans.md#capturing-instructions-inputs-and-outputs), checked 2026-12-02; the GenAI-specific conventions are marked `Development`.
