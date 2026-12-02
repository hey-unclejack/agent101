# Permissions and Guardrails

*Uncle Jack's Agent Notes · Updated 2026-12-01 · About 7 minutes*

An agent can find a job posting. Should it also send an application without
asking? I would draw the line before the application code runs: some requests
can proceed, some need a person's confirmation, and some are outside the
assistant's authority.

<!-- lesson-layer: plain -->

## One assistant, three kinds of request

Let's continue with the Northstar Books job-search assistant. It has a list of
jobs someone saved. Looking through that list is a small, reversible action.
Submitting an application represents the person to an employer. Emailing an
employer when the person asked only to search goes beyond the task.

I would give those requests different outcomes:

<!-- visual-id: permission-outcomes -->

| Request | Example policy outcome | Why |
|---|---|---|
| Search saved Northstar Books jobs | Allow | It reads information already saved in the assistant. |
| Submit an application for a named job | Ask first | It sends something on the person's behalf. |
| Email an employer without being asked | Deny | This operation exists, but the assistant was not given authority to use it. |

This is one example policy, not a universal list every agent must use. The
useful question is: **what has this assistant actually been authorized to do?**
The principle of least privilege says a system should receive only the access
it needs for its assigned work. It is a general security principle, not an
agent-specific recipe. ([NIST SP 800-53 Rev. 5, AC-6](https://csrc.nist.gov/CSRC/media/Projects/risk-management/800-53%20Downloads/800-53r5/SP_800-53_v5_1-derived-OSCAL.pdf#page=39).)

## Check before anything happens

A model can request a tool, but the request is not permission. The application
must check the requested action before calling the function that performs it.
Even when an email handler exists and can be offered as a tool, the policy can
still refuse to authorize it.
If the decision is “deny,” that function never runs. If the decision is “ask,”
the application pauses and asks about that particular action; a “no” also
stops the function from running.

```mermaid
flowchart TD
    %% visual-id: permission-gate
    accTitle: A permission check before a tool runs
    accDescr: A requested action reaches a policy decision. If policy does not allow it, the request is denied and stops. If allowed, the application checks whether confirmation is required. Actions that do not need confirmation reach the handler. If confirmation is required, the person is asked about that request; approval reaches the handler and rejection stops.
    A[Tool request arrives] --> B{Does policy allow this action?}
    B -- No --> X[Stop: deny request]
    B -- Yes --> C{Is confirmation required?}
    C -- No --> H[Run the tool handler]
    C -- Yes --> D[Ask about this action]
    D --> E{Did the person approve?}
    E -- No --> Y[Stop: do not run handler]
    E -- Yes --> H
```

Read it from top to bottom: every path reaches the handler only when policy
allows the action, and the confirmation-required path reaches it only after
approval. A list of tools can limit what the model may request, but the
application still needs to enforce permission where the action is carried out.
Risks such as tool misuse and excessive privileges are recognized in current
agent security guidance. ([OWASP Top 10 for Agentic Applications 2026: ASI02,
ASI03](https://genai.owasp.org/top-10-for-agentic-applications-2026/).)

This small confirmation is not a complete approval system. In a real
application, the person needs to see exactly what will be sent, and the
approval must apply to that specific action. Chapter 13 will look at the fuller
human-review flow. For now, keep the main boundary in mind: **check first;
perform the action only after the policy permits it.**

<!-- lesson-layer: advanced -->

## Put the policy at the dispatch boundary

The code example makes all three outcomes visible without a model, account, or
network connection. It uses local fictional job data and a pretend submission
handler. That handler records a submission in memory; it does not contact an
employer.

The first excerpt names the policy and the functions that perform the actions.
The policy is an ordinary application-owned map: searching is allowed, while
submitting needs a confirmation. The handler is the function that carries out
one named action.

```python
--8<-- "agent-notes/08-permissions-and-guardrails/example/permissions.py:policy-and-handlers"
```

Next, turn every action missing from the policy into a denial. Notice that
`email_employer` has a handler in this example, but no permission entry. It is
therefore available to the application yet still unauthorized. An unknown
policy value also stops the request instead of being treated as permission.

```python
--8<-- "agent-notes/08-permissions-and-guardrails/example/permissions.py:permission-check"
```

The dispatcher checks the decision before looking up and calling the handler.
For a confirmation-required request, it shows the named employer and role and
continues only when the answer is `yes`. A declined or unknown request returns
before execution.

```python
--8<-- "agent-notes/08-permissions-and-guardrails/example/permissions.py:confirmation-and-dispatch"
```

The small demonstration first searches, then asks about a fictional
submission, then tries to email an employer. The email handler exists, but the
policy does not authorize it. Run the program locally and answer `yes` or `no`
at the prompt to see the two confirmation paths.

```python
--8<-- "agent-notes/08-permissions-and-guardrails/example/permissions.py:demo"
```

Here is the complete program assembled from the same source file:

```python
--8<-- "agent-notes/08-permissions-and-guardrails/example/permissions.py:complete-program"
```

The `--8<--` comments in the source only mark the excerpts shown in this
article; Python ignores them. The [example README](example/README.md) gives
the run command, expected behavior, and automated checks.

There are limits to what this proves. The program verifies its own local
dispatch paths; it does not connect to a model or employer, authenticate a
person, validate a real application, or secure a production system. The
three-way outcome map is a teaching choice, and a console prompt is only a
tiny demonstration of confirmation. The shareAI-lab permission chapter helped
me notice the teaching value of inserting a permission check before the
existing tool handler, while its own README warns that its string-matching
deny-list example is not a complete security boundary. ([shareAI-lab,
`s03_permission/README.zh.md`](https://github.com/shareAI-lab/learn-claude-code/blob/main/s03_permission/README.zh.md),
[`code.py`](https://github.com/shareAI-lab/learn-claude-code/blob/main/s03_permission/code.py),
checked 2026-12-01.)

The reusable idea is narrower than any particular policy design: **a tool
request is a proposal; trusted application code checks it before execution.**

## References

- NIST, [SP 800-53 Rev. 5, AC-6 Least Privilege](https://csrc.nist.gov/CSRC/media/Projects/risk-management/800-53%20Downloads/800-53r5/SP_800-53_v5_1-derived-OSCAL.pdf#page=39).
- OWASP, [Top 10 for Agentic Applications 2026](https://genai.owasp.org/top-10-for-agentic-applications-2026/), including [ASI02 Tool Misuse](https://genai.owasp.org/agentic-applications-2026/asi02-tool-misuse-and-exploitation/) and [ASI03 Identity and Privilege Abuse](https://genai.owasp.org/agentic-applications-2026/asi03-identity-and-privilege-abuse/).
- OpenAI, [Guardrails and human review](https://developers.openai.com/api/docs/guides/agents/guardrails-approvals), checked 2026-12-01.
- shareAI-lab, [`s03_permission/README.zh.md`](https://github.com/shareAI-lab/learn-claude-code/blob/main/s03_permission/README.zh.md) and [example code](https://github.com/shareAI-lab/learn-claude-code/blob/main/s03_permission/code.py), checked 2026-12-01.
