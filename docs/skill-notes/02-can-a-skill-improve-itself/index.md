# Can a Skill Improve Itself?

<!-- lesson-layer: plain -->

> I clicked Print in Chrome and got a blank page. I tried the same page in Safari and it printed fine.

Imagine the [issue report skill from chapter 1](../01-how-anthropic-s-skill-creator-builds-a-skill/index.md) puts both browsers on the Environment line. It followed our rule exactly. The customer actually used both. Now an engineer has to read the whole email to find out which browser to open to reproduce the problem.

I change the last line to “Chrome”. Then I open a fresh conversation. **What would have to happen for the next report to benefit from my correction?**

## The part worth remembering

“Leave Safari out of this report” fixes one report. A different customer might have trouble in Safari tomorrow. I need to explain what the field means to our team.

> Under Environment, list the conditions in which the problem occurred. If a second attempt worked, keep that comparison in Observed result.

I would check this with the engineers first. Another team might want every environment tested. A one-time request to shorten a report is also a poor reason to change everyone's instructions.

Even a sensible change can lose useful details. Suppose a second customer did all the tests on a tablet. The page went blank in Edge. A rule that keeps only the browser named in the sentence about the failure drops the tablet. Now I have two examples to check before I replace the old rule.

A skill can improve across jobs when a person or a program collects corrections, proposes a change, tests it and saves an accepted version where the next job can find it. Parts of that work can run automatically. A conversation can also get better simply because the correction is still in view. To tell the difference, I want to see **what changed on disk and which version the next job used**.

<!-- lesson-layer: advanced -->

## 1. Find out which part failed

The [Agent Skills specification](https://agentskills.io/specification) describes a file of instructions, `SKILL.md`, and optional resources that an agent can read. The format supplies no automatic editor. In this chapter the change lives in a resource. The underlying model needs no retraining.

Before editing anything, I'd check the run, meaning one attempt to handle the request. Was the right skill loaded? Did the input include both attempts? Did the agent follow the rule? If the email was cut off after “Chrome”, rewriting the instructions would leave the missing text missing.

Here the agent had the whole message. The old rule admitted both browsers. Our engineers have clarified the purpose of the field. I'd save a small, anonymized case with the version, the message, the actual line, the corrected line and the engineer's reason. The correction becomes a test only after we've decided it should apply again.

## 2. Freeze the starting point

Anthropic's [Skill Creator instructions](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L163-L188) tell the author to copy an existing skill before editing. That copy gives us a baseline. Its [review loop](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L267-L321) uses feedback to revise and rerun cases.

To watch a change happen locally, I made a small variation of the chapter 1 skill. Its [instructions](example/issue-brief/SKILL.md) tell the reader to consult [a list of allowed roles](example/issue-brief/references/environment.json). I call this starting version **v1**. The labels belong to this example.

- `failed` marks a detail tied to the failed attempt, such as Chrome.
- `worked` marks a detail specific to a successful attempt, such as Safari.
- `shared` marks a condition present throughout, such as the tablet.
- `guess` marks a suggestion the customer never confirmed.

The [fictional messages](example/cases.json) already have these labels. The program reads the list in v1 and keeps the values whose roles are allowed. It starts with `failed`, `worked` and `shared`. An empty result means “Not stated”.

```python
--8<-- "skill-notes/02-can-a-skill-improve-itself/example/evolve.py:select"
```

This experiment covers just the Environment line. A person supplied the labels. The program cannot infer them from email or check the rest of the report.

## 3. Let the correction propose a rule

The reviewer accepted Chrome and removed Safari. What if we keep the roles of all the accepted values? The function below looks up each accepted value in the labeled facts. It saves roles, so a particular browser name never becomes a rule.

```python
--8<-- "skill-notes/02-can-a-skill-improve-itself/example/evolve.py:learn"
```

With only that first correction, the proposed list contains just `failed`. Call it **A**. A now gets the Chrome case right. Since we built it from that very answer, this tells us little about the next email.

## 4. Look for a loss and feed it back

I keep some cases the old version handled correctly. Checking those again is a **regression test**. [Anthropic's evaluation guide](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) distinguishes protecting existing behavior from testing a new capability.

The tablet case exposes A's mistake. The reviewer expects both the tablet and Edge. A returns just Edge. The program takes the case it missed and adds it to the original correction. Running the same learning function again recovers `shared` alongside `failed`. That gives us **B**.

Here are the Environment values from the local exercise. Read down the first case to see the fix and down the second to see what it cost.

<!-- visual-id: environment-comparison -->
| Rule | Retry | Tablet |
|---|---|---|
| v1 | Chrome, Safari | tablet, Edge |
| A | Chrome | Edge |
| B | Chrome | tablet, Edge |

A and B both fix the complaint. Only B keeps the device. Once the tablet case helped produce B, it became part of the material used to design the rule.

## 5. Give the candidate a test it hasn't seen

I set aside a message in which Firefox worked and Edge failed. It reverses the order of success and failure. The desired result is Edge. This case stays out of both proposals. If B fails here, I keep v1. If I use that failure to revise the rule, I'll need another fresh check.

The example requires a real correction to the starting result, a passing answer on that case, and no misses on the other checks. The last group includes the old question “Could this be a Chrome issue?” A guess still supplies no browser.

```python
--8<-- "skill-notes/02-can-a-skill-improve-itself/example/evolve.py:accept"
```

This is my acceptance rule for a small, deterministic exercise. With a live agent, I'd also hold the model, tools and inputs steady, use independent sessions, repeat the trials and read the full reports. [The Agent Skills evaluation guide](https://agentskills.io/skill-creation/evaluating-skills) explains why individual results matter even when an average looks good.

## 6. Separate approval from activation

Run `python3 evolve.py` inside the [example directory](example/README.md) with Python 3.10 or later. The [complete program](example/evolve.py) uses the standard library and temporary files. It proposes and checks the changes automatically. B passes, yet the active version stays v1.

Run `python3 evolve.py --approve` to rehearse a reviewer's approval. The program repeats the checks, saves B as **v2** and changes a file called `active` to point to it. A new request reads that pointer and loads the saved list. This time Chrome worked and Safari failed. The result is Safari.

In a shared system I'd tie approval to the exact revision tested. An owner might authorize automatic updates for a narrow, mechanically verifiable rule. A change to the meaning of a report field still needs the team's judgment. The version switch here is a teaching design. [Research on evolving skill libraries](https://arxiv.org/pdf/2607.10113v1#page=10) treats verification, storage, retrieval and rollback as distinct decisions.

## 7. Prove that the old version is still usable

At the end of the approved run the program deliberately switches back to v1 and repeats the last request. Both Chrome and Safari reappear. This is a rollback drill. The temporary directory disappears when the program exits. No installed skill changes.

If a later report reveals a real regression, I'd preserve it as a new case, restore the previous copy and check what the next run loads. Restoring a file can't repair reports already sent.

Where does “self” enter the picture? In the [MUSE-Autoskill research system](https://arxiv.org/pdf/2605.27366v2#page=7), an agent can inspect a failed check, call `update_skill` to patch the package and check again. Text-only skills can have weaker feedback than code with tests. These sources were checked on 2026-12-13.

In our exercise the computer proposed both revisions and found the lost tablet. A human supplied the meaning of the field and the accepted answers. The most revealing moment came after the switch, when Safari appeared on the very line I'd once removed it from.
