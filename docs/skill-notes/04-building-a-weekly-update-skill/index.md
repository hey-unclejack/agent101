# Building a Weekly Update Skill

<!-- lesson-layer: plain -->

> Jo finished the invitation.

On Friday afternoon that sentence sounds ready for the weekly update. Before I send it, I'd want to know what Jo finished. The draft? The review? Did the invitation reach anyone?

In [the pilot meeting](../03-walking-through-a-meeting-notes-skill/index.md), Jo volunteered to draft an invitation for the library's new pickup service. Here's what the project log says a few days later.

> **Monday** — Mei will confirm the East desk hours by Friday.
>
> **Wednesday** — Mei confirmed the East desk hours.
>
> **Thursday** — Jo finished the first draft of the invitation.
>
> **Friday** — We can't send the invitation until someone checks the step-free route. Lin will walk it on Monday.

I can honestly say the team completed two things. Mei confirmed the hours. Jo finished a draft. Sending the invitation is blocked, and Lin has a next step. Readers can tell what to celebrate and where to help.

## One entry can do two jobs

I used to think the work was sorting notes into piles. The Friday entry breaks that approach. Put the whole thing under “Blockers” and Lin's plan is easy to miss. Put it all under “Next steps” and a teammate might assume the invitation can go out now.

I get a better update by splitting **one note into separate claims**. The constraint goes under Blockers. The planned walk goes under Next steps. Going in the other direction, I can combine Monday's plan and Wednesday's confirmation into one completed item. Otherwise Mei looks like she still owes us an answer.

This is a useful job for a skill when the same questions come up every week. A request for a full chronological record would need a different treatment. The weekly summary deliberately drops a detail about when Mei first made her promise.

It also can't tell us whether anyone sent an invitation after the log ended. When the notes stop at a draft, I stop there too.

<!-- lesson-layer: advanced -->

## 1. Start with the update you would trust

Try writing the report before drafting the skill. My request is “Write the East pickup pilot's weekly update from these notes. The team needs to know what moved and where it can help.”

Here's the [input](example/week.txt) with a short ID for each note. I use those IDs only to make checking easier.

```text
--8<-- "skill-notes/04-building-a-weekly-update-skill/example/week.txt"
```

My [reference update](example/update.txt) has four lines of work. Before reading on, find the ID that appears twice and the one that disappears.

```text
--8<-- "skill-notes/04-building-a-weekly-update-skill/example/update.txt"
```

W4 appears twice because it supports two different claims. W1 disappears because W2 resolves it. A rule that demanded one output line per note would fail both tests.

## 2. Give the skill a narrow job

Create a folder called `weekly-update`. Inside it, create `SKILL.md`. The [Agent Skills specification](https://agentskills.io/specification) allows a skill to consist of this one file.

I start the description with the input and the result. Someone has progress notes and wants a weekly update. Then I add situations where that wording may vary, such as a team status report for the week. A transcript asking for decisions still belongs with the meeting notes skill. Having the same project name in both requests shouldn't decide which one to use.

The [authoring guide](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L62-L98) puts the selection clues in the description. I'll keep the project's specifics in the input. That way the same instructions can summarize another team's week.

## 3. Write instructions around the mistakes

My first instruction might have been “Summarize the week's achievements.” That gives no guidance about an entry containing a blocker and a plan. I'd replace it with three decisions.

1. **What is the unit of work?** Split claims before sorting them. Track drafting and sending separately.
2. **Which evidence is current?** Use a later entry when it clearly resolves the same action. If two entries disagree and the order is unclear, flag the uncertainty.
3. **What earns a heading?** Completed needs evidence of completion. Blockers needs a stated obstacle. Next steps needs a plan someone actually mentioned.

Here's the [resulting file](example/weekly-update/SKILL.md). Copy just the `weekly-update/` folder to reuse the skill. The other files in the example directory belong to the exercise.

```markdown
--8<-- "skill-notes/04-building-a-weekly-update-skill/example/weekly-update/SKILL.md"
```

The instruction to write “None reported” in an empty section is deliberate. Under Blockers, those words describe our evidence. “There are no blockers” makes a claim about the entire project. A short format can preserve that distinction. The [Agent Skills writing guidance](https://agentskills.io/skill-creation/best-practices) recommends matching the level of detail to how much the task can vary. Sources checked on 2026-12-13.

## 4. Try the skill on a clean request

With a client that supports skills, make this folder available and start a fresh conversation. Supply the weekly request and the progress notes. Keep the reference update out of the conversation. Check that the client used the intended instructions before judging the result. You can also give the file to a reader and ask them to follow it by hand.

I check placement and wording separately. For placement, use Python 3.10 or later in the [example directory](example/README.md) and run `python3 check.py`. The [local check](example/check.py) reads the supplied report and tests a copy with the blocker moved into Completed. The report should pass and the moved line should fail. The command runs outside the skill and makes no model call.

Now leave the headings and IDs alone and replace “Jo finished the first draft of the invitation” with “Jo sent the invitation”. The check can miss that change. Read the verbs against the original notes, especially when the summary sounds more definitive than the log. [The output evaluation guide](https://agentskills.io/skill-creation/evaluating-skills) gives a reason to keep both kinds of checks.

## 5. Change one fact and predict the next report

Imagine a new entry before the reporting period closes. “Lin checked the route early. The team confirmed the route is accessible and cleared the invitation for sending.”

Now the route check belongs in Completed. The old blocker has cleared, and the planned walk no longer belongs in Next steps. I still can't report that invitations went out. Permission to send and proof of sending answer different questions.

I would save that variation with the original example. The next time I shorten the skill, those two versions of the same week will tell me whether it still respects the difference between a draft, a clearance and a delivery.
