# Walking Through a Meeting Notes Skill

<!-- lesson-layer: plain -->

> Lin — Someone still needs to check the step-free route.

Who should I put next to that task in the meeting notes?

I can see why a hurried note-taker might write “Lin”. The name and the task are right next to each other. But if I send those notes to the team, everyone else might wait for Lin to do a job nobody took.

I'd keep the task and write “Unassigned”. That one word gives us something useful to discuss before the next meeting.

## Five lines from a pilot meeting

Imagine a library testing a new way to collect reserved books. I want a record of what the team decided and what people need to do next. Here's the entire fictional meeting.

> **Lin** — Could we start pickup at both branches?
>
> **Jo** — We've agreed to start at East only. West is still undecided.
>
> **Mei** — I'll confirm the East desk hours by Friday.
>
> **Lin** — Someone still needs to check the step-free route.
>
> **Jo** — I'll draft the invitation.

Three people spoke. They made one decision and identified three tasks. Only one task has a deadline. Friday belongs to Mei's promise to confirm the hours. Moving Friday onto every line would silently change the plan.

I'd ask a colleague to read the proposed notes backward. For each claim, point to the words that support it. “Both branches” is right there in the first line, but it's inside a question. A search for the words alone would let a proposal pass as a decision.

That backward check gives me the shape of a **meeting notes skill**, a reusable set of instructions for making this particular record. I'd use it when someone wants decisions and follow-ups. Someone asking for a translation needs all five turns, including the suggestion we left out of the decision list.

The skill can keep the uncertainty visible. If the team made more assignments after the recording stopped, someone who was there still needs to supply them.

<!-- lesson-layer: advanced -->

## 1. Start with two requests for the same file

The [source transcript](example/transcript.txt) gives every turn a stable identifier. The labels are just handles for finding the evidence again.

```text
--8<-- "skill-notes/03-walking-through-a-meeting-notes-skill/example/transcript.txt"
```

I would try these two requests in separate conversations.

- “Pull out the decisions and action items from this transcript so I can send them to the team.”
- “Translate the whole transcript into Japanese. Keep each speaker's name.”

The first should use the skill. The second should skip it. The words “meeting” and “transcript” alone would be weak clues. I'd put the requested deliverable in the description. The [Agent Skills guide to testing descriptions](https://agentskills.io/skill-creation/optimizing-descriptions) calls similar requests with a different purpose particularly useful negative cases.

These are expected choices. To observe actual selection, make the skill available and check which instructions the client loaded. Explicitly handing the agent the file would skip that part of the test.

## 2. Read the complete skill from the top

Here is the [whole skill](example/meeting-notes/SKILL.md). The part between the dashed lines helps identify a suitable job. The rest tells an agent what to do once selected. That split follows the [Agent Skills specification](https://agentskills.io/specification), checked on 2026-12-13.

```markdown
--8<-- "skill-notes/03-walking-through-a-meeting-notes-skill/example/meeting-notes/SKILL.md"
```

I read the body in the order a note-taker needs it. First decide which statements belong. Then attach the details supported by each statement. Format the result last. Starting with an empty grid of names and dates can make filling the grid feel like the goal.

The rules for missing details are deliberately different. “Unassigned” means the record establishes no owner. “Not stated” means there's no due date in the evidence. The task itself survives either gap. Those are conventions I chose for this team.

## 3. Follow each claim into the result

At **T1**, Lin proposes two branches. At **T2**, Jo confirms the narrower decision. We can record East as the starting point and leave West open. “West rejected” would be as misleading as “West approved”.

At **T3**, the words “I'll” bind the task to Mei. “By Friday” gives us the deadline, but without the meeting date I would preserve the speaker's wording. Converting it to a calendar date would introduce a guess.

At **T4**, the team needs an access check. Nothing assigns it. At **T5**, Jo commits to writing an invitation. The recording gives us an owner with no deadline. Those last two lines test different parts of the rule.

This is my [expected result](example/notes.txt), written by hand so we can challenge it.

```text
--8<-- "skill-notes/03-walking-through-a-meeting-notes-skill/example/notes.txt"
```

The short identifiers earn their space when someone asks why the invitation has no deadline. I can find the promise at T5, then show that Friday appears in a different commitment.

## 4. Try to break the notes

The [example folder](example/README.md) includes an optional [checker](example/check.py) for these five lines. With Python 3.10 or later, run `python3 check.py` there. It checks the sample's sections, evidence identifiers, owners and due dates. It also tests what happens when a copy assigns the route check to Lin. The sample should pass and the altered copy should fail.

Now imagine changing only “West is undecided” to “West is approved” while keeping the same identifier. A check on the identifier would still pass. I need to compare the meaning with T2. This is why the [output evaluation guide](https://agentskills.io/skill-creation/evaluating-skills) pairs objective checks with human review.

For a new test, change T4 itself to “I'll check the step-free route.” Now Lin belongs on the line. Keep “Not stated” for the due date. This small change tests whether the skill follows the evidence or has memorized the answer to our first meeting.

The checked sample is a reference answer. No model generated the notes or chose the skill during the local check. In a live trial I would also read the translation. If it silently dropped the first speaker's question, the user would have lost part of the meeting even if every extracted decision was right.

One last distinction will matter when we write the weekly update. Mei promised to confirm the hours. We still need evidence that she did.
