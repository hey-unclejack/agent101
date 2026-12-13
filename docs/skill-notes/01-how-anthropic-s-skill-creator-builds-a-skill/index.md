# How Anthropic's Skill Creator Builds a Skill

<!-- lesson-layer: plain -->

> That last report is right. Can you use Skill Creator to turn what we just did into a skill?

What should Claude save when I say “what we just did”? Imagine I turn support emails like this one into reports for engineering.

> I clicked Export in Safari and the page went blank. Maybe yesterday's update broke it.

Suppose the first report blames the update. I correct it.

> We don't know the cause yet. Give engineering just three lines. What did the customer do? What did they see? What were they using?

The customer clicked Export, the page went blank, and the browser was Safari. Tomorrow all three details could change. **What I want to keep is how we decided what counted as evidence.**

## What would you write down for the next person?

A **skill** gives an agent instructions it can reuse on similar work. For one email, my correction in the conversation may be enough. A daily handoff is worth writing down.

Anthropic's [Skill Creator](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L1-L28) is itself a skill. It guides Claude through this writing job, from recovering the procedure in our conversation to drafting instructions, trying them on new emails and revising them with me.

What if the customer leaves out the browser? The first email gives Claude no guidance. I want engineering to get the report right away, so I'd tell Claude to put “Not stated” on an empty line.

Now try the instruction “Record any browser the customer mentions” on a different message.

> I clicked Print and the page went blank. Could this be a Chrome issue?

I'd still write “Not stated”. The customer is guessing at a cause. I would amend the instruction to record a browser only when the customer says they used it.

The first email gave me a format. The second exposed a judgment hidden in the last line. I try a new case when a rule seems obvious. A few examples can reveal a gap without proving that we've found them all.

<!-- lesson-layer: advanced -->

## Two files called `SKILL.md`

Claude reads [Anthropic's `skill-creator/SKILL.md`](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L1-L28) to learn **how to build a skill**. It writes `issue-brief/SKILL.md` to tell a future agent **how to prepare a report**. The interview and review tools stay with the creator.

I checked the source on 2026-12-13. The dialogue, drafts and possible answers illustrate the Claude Code workflow for a new skill. An existing draft can go straight to trials.

## 1. Recover the procedure from the conversation

In [Capture Intent](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L45-L54), Claude looks for tools, steps, corrections and formats in the conversation. It can recover my email, my objection to guessing the cause and the three lines I accepted. Nothing suggests it should submit a ticket.

Claude checks four decisions with me.

1. **Task.** Turn one customer message into a report for engineering.
2. **When to use it.** I ask for an internal report or an engineering handoff. A customer reply is a separate job.
3. **Output.** Three lines in order, labeled Action, Observed result and Environment.
4. **Tests.** Yes. We can check each field against the customer's words.

I can now describe the procedure in one sentence. Read the message, pull out the reported facts and fit them into three lines for engineering.

## 2. Ask the question the sample left open

[Interview and Research](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L56-L60) covers edge cases, samples, dependencies and success criteria. If engineering had a standard form, Claude could inspect it now. Here the missing piece is a decision.

> **Claude** — Which details belong under Environment? What if I can't fill a line?
>
> **Me** — Include whatever we have about the browser or device. Keep all three lines and use “Not stated” for an empty one.

Claude can now write a rule for missing information. We still haven't said how to handle a browser mentioned in passing.

## 3. Write the name and description

The [Agent Skills specification](https://agentskills.io/specification) calls for a folder containing `SKILL.md`. Two lines of three dashes enclose its YAML header, a short set of fields. The required `name` must match the folder. I chose `issue-brief`.

The other required field, `description`, has two jobs. “Helps with support emails” fits even a request to draft an apology. I'd give the first sentence the input and output from our interview, then use the second to name the requests that should trigger the skill.

In [Skill Creator's guide](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L62-L98), Claude sees these fields before deciding whether to read the body. That's why the words “hand off” belong up front. In the draft below, `>-` lets a single description span several lines.

## 4. Turn the answers into instructions

The [writing guide](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L115-L139) recommends direct instructions and reasons. In the [first draft](example/draft/issue-brief/SKILL.md), the body starts with my correction about guessing the cause. The missing-field rule comes from the interview. The last three lines define the report.

```markdown
--8<-- "skill-notes/01-how-anthropic-s-skill-creator-builds-a-skill/example/draft/issue-brief/SKILL.md"
```

I can check the draft against the original email by writing out the three lines I expect.

> **Action** — Clicked Export
>
> **Observed result** — The page went blank
>
> **Environment** — Safari

One file covers this job. The [optional folders](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L73-L98) solve specific problems. A long field guide can go in `references/` with instructions on when to read it. A report template belongs in `assets/`. If trials reveal a [repeated conversion task](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L298-L304), Claude could put the program in `scripts/`.

## 5. Turn the uncertain line into test cases

Skill Creator now [proposes 2–3 realistic requests](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L141-L161) for review. I'd ask for an engineering report in both cases and vary just the evidence for Chrome.

- “I clicked Print in Chrome and the page went blank.” I expect Chrome on the last line.
- “I clicked Print and the page went blank. Could this be a Chrome issue?” I expect “Not stated”.

In [`evals/evals.json`](example/issue-brief/evals/evals.json), each case has an `id`, a `prompt` for the agent, an `expected_output` for the reviewer and a `files` list. The prompt includes the email, so the list is empty. The expected answer stays out of the prompt.

## 6. Compare the work and ask for feedback

For each case, the [Claude Code procedure](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L163-L205) starts two subagents, independent workers given the same request. One gets the draft's path. The other provides a **baseline** by doing the job without the new skill. For an existing skill, save a copy before editing to use as the baseline.

Each case in `issue-brief-workspace/iteration-1/` gets separate `with_skill/outputs/` and `without_skill/outputs/` folders. The workspace sits beside the new skill.

While the workers run, Claude writes specific checks called **assertions**. Did the second report keep the Print action, record the blank page and mark the environment “Not stated”? If both workers pass, that case alone gives little evidence the draft helped.

The [review process](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L221-L282) saves each judgment and its evidence in `grading.json`. Claude runs `eval-viewer/generate_review.py` to show the results. The **Benchmark** tab summarizes pass rates, time and token use. In **Outputs** I can read each report and leave comments. Without separate workers, the guide offers a [simpler review in conversation](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L420-L432).

## 7. Change the rule that led to the mistake

Suppose both reports written with the draft say “Environment — Chrome”. I would leave a comment on the second one.

> In the second email, Chrome appears only in a question about the cause. We still don't know which browser the customer used.

Claude reads `feedback.json` and [generalizes the correction](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L292-L321). Banning Chrome would break the first case. The [revision](example/issue-brief/SKILL.md) changes just the last instruction, from looking for a mention to looking for evidence of use.

```markdown
--8<-- "skill-notes/01-how-anthropic-s-skill-creator-builds-a-skill/example/issue-brief/SKILL.md"
```

With Python 3.10+, run `python3 compare.py` in the [example directory](example/README.md). The [comparison helper](example/compare.py) displays that edit and the two expected reports. It reads local files only. The reports are examples written for this chapter. No live Claude trial was run.

Skill Creator would rerun both cases and baselines in `iteration-2/`. I'd add “I tapped Print on my tablet and the page went blank. Would switching to Firefox help?” A good revision keeps the tablet and leaves Firefox out. Each review can lead to another edit until the user is satisfied or further changes stop helping.

## 8. Check when Claude would choose the skill

One worker had the draft's path. Would Claude choose the skill on its own? For the optional [description check](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L333-L404), this version asks Claude to draft 20 requests. The author reviews the wording and corrects the expected choices before testing. Here are two examples.

- “Prepare an issue report for engineering from this support thread” should select it.
- “Use this support thread to write a reply asking the customer which browser they used” should leave it alone.

The [test script](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/scripts/run_eval.py#L35-L178) puts a candidate description in a temporary Claude Code command and looks for an early `Skill` or `Read` call matching it. An unrelated tool call can end the check early. The [optimizer](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/scripts/run_loop.py#L189-L235) compares candidate descriptions. Claude can put the winner back in `description` and show the author what changed. If Claude already used the skill and filled in the wrong browser, I'd revisit step 4 and check the wording of the instructions.

## 9. Inspect the finished package

The [handoff instructions](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L408-L416) call for packaging when `present_files` is available. The [packager](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/scripts/package_skill.py#L17-L104) checks the file structure and creates a ZIP archive with a `.skill` extension. It skips the skill's top-level `evals/` folder.

I ran the pinned packager locally on the revised folder and opened `issue-brief.skill`. It contained one file, `issue-brief/SKILL.md`, byte for byte identical to the revision. The customer messages stayed behind. The rule they helped us write went into the package.
