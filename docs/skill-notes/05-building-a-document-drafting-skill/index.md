# Building a Document Drafting Skill

<!-- lesson-layer: plain -->

> Please turn Friday's notes into a one-page brief for the library manager. We need a decision about sending the East invitations.

I already have a [weekly update](../04-building-a-weekly-update-skill/index.md). It says Mei confirmed the desk hours, Jo finished the draft, and Lin plans to check the step-free route. Why write another document?

The manager needs to answer a question. **May the team send the invitations once the route check passes?** If that question is buried at the end of a progress report, the manager could read the whole thing, thank us for the update and move on.

I'd put the question first. Then I'd give the manager the facts needed to answer it, the condition that still matters and the action that would follow a yes.

## The two blanks I would keep visible

The team's usual brief asks who will do the work and when it's due. The notes offer a tempting pair of answers. Jo and Monday.

Jo wrote the invitation. Monday belongs to Lin's walk. Neither fact tells us who will send the invitation or when. I'd leave the manager two questions. Who will send it? When should it go out?

That is why I like a template here. It keeps asking about the same details even when the source material skips them. It also gives the drafter a place to say what is missing. A beautiful page with an invented deadline would be less useful than a draft that exposes the gap.

If I needed one informal message, I'd probably just write the question. When several teams submit briefs to the same manager, a shared layout saves the reader from hunting for the decision in each one. The person reviewing the draft still has to check that the question hasn't turned into a claim of approval.

<!-- lesson-layer: advanced -->

## 1. Separate the layout from the instructions

Start with a folder called `decision-brief`. Put the reusable procedure in `SKILL.md` and the document outline in `assets/brief-template.txt`. A template is a static resource used to create the output, one of the uses of [assets in the Agent Skills specification](https://agentskills.io/specification).

I want the person editing the layout to be able to move a section without also finding a second copy inside the instructions. The skill can tell the agent how to fill the slots and ask it to preserve the order in the file it reads.

Here is the [template](example/decision-brief/assets/brief-template.txt). Each word starting with a dollar sign marks a place for a value. Those markers are a convention for this exercise.

```text
--8<-- "skill-notes/05-building-a-document-drafting-skill/example/decision-brief/assets/brief-template.txt"
```

Read the labels before filling anything in. The decision is a question. The prerequisite records what has to happen first. The owner and due date belong to the proposed next action. That last relationship rules out copying a convenient date from elsewhere.

## 2. Tell the agent when to open the template

The [skill file](example/decision-brief/SKILL.md) names the relative path and says what to do if the template is missing. The [Skill Creator guide](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md#L73-L98) recommends pointing from the main instructions to the resources needed for the job. The [authoring guidance](https://agentskills.io/skill-creation/best-practices) also illustrates how an explicit format helps when the shape of a response matters. Sources checked on 2026-12-13.

```markdown
--8<-- "skill-notes/05-building-a-document-drafting-skill/example/decision-brief/SKILL.md"
```

There are two different missing-information problems here. If the layout file is absent, I can't promise the usual format. I would ask for that file. If the file is present and the notes lack an owner, I can still produce a useful draft and mark the question for review.

## 3. Fill one slot at a time

For this exercise I go back to Friday's log, before the hypothetical early inspection at the end of the previous chapter. Here are the [project notes](example/project.txt) the agent receives with the request.

```text
--8<-- "skill-notes/05-building-a-document-drafting-skill/example/project.txt"
```

I separate the facts into four groups before writing.

1. **Request.** The team wants conditional approval. Keep the sentence a question, including the condition.
2. **Evidence.** The hours are confirmed and a draft exists. Neither fact settles the decision.
3. **Prerequisite.** Lin plans a walk on Monday. The result is still unknown.
4. **Handoff.** The proposed action is sending the invitations. I can't assign it to the draft author or use the inspection date as the deadline.

This is the [draft I would take to the manager](example/draft.txt).

```text
--8<-- "skill-notes/05-building-a-document-drafting-skill/example/draft.txt"
```

The sentence “Send the East invitations” is safe to read in context because the heading makes it conditional on approval. If someone extracts just that line to create a task, the condition needs to travel with it. The skill ends at drafting.

## 4. Check the document in two passes

I saved my choices in a small [field map](example/fields.json). Each name in the template has a matching value. I wrote the two unanswered questions into that file deliberately. A missing entry in the map would mean we skipped a slot while drafting.

Run `python3 render.py` in the [example directory](example/README.md) with Python 3.10 or later. The [renderer](example/render.py) substitutes the supplied values into the actual template and compares the result with the saved draft. It also removes the `owner` entry from a copy to check that an unfilled slot interrupts rendering. Python's [template substitution](https://docs.python.org/3.10/library/string.html#template-strings) supplies that missing-key check.

This is a local test of assembly. A person wrote the field map. The command makes no model call. The renderer stays outside the skill folder, so the reusable skill still consists of the instructions and template.

Now read the filled document against the project notes. Imagine replacing the owner question with “Jo” in both the field map and the saved draft. The two files would agree. What sentence in the notes would support that assignment? None. This is where the [human review step](https://agentskills.io/skill-creation/evaluating-skills) earns its time.

## 5. Change one fact without moving the others

Give the agent one additional line. “Jo agreed to send the invitations once the manager approves and the route check passes.”

I expect Jo to replace the owner question. The due date stays open. Approval and the check remain prerequisites. If the draft now gives Monday as the sending deadline, the skill still has trouble keeping a date attached to the right action.

That last test is the one I'd keep next to the template. It tells me whether a future edit can fill a blank while leaving the other one honestly unanswered.
