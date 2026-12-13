# Skill Notes Outline

The series follows a skill from its first draft through a revision prompted by user feedback. A worked example and three hands-on chapters apply the same approach to recurring tasks.

1. How Anthropic's Skill Creator Builds a Skill

    Trace how it captures intent, drafts `SKILL.md`, and writes test prompts. In the Claude Code workflow, follow the same prompt through a run with the skill and a baseline run, then see how human feedback informs the next draft. Cover testing when the description triggers the skill as a separate check. Source checked 2026-12-13. [Anthropic's Skill Creator source](https://github.com/anthropics/skills/blob/b9e19e6f44773509fbdd7001d77ff41a49a486c1/skills/skill-creator/SKILL.md).

2. Can a Skill Improve Itself?

    Follow a correction to the issue report skill from chapter 1. Decide what to keep, turn a failure into a test, and compare proposed revisions against the current version on new and previously successful cases. Trace who can approve or automate an update, how the next run picks it up, and when to roll back.

3. Walking Through a Meeting Notes Skill

    Follow one example from a meeting transcript and a user request to the skill's description, instructions, and expected output. Check the results for decisions, action items, and missing owners or due dates. Use a request to translate the same transcript to examine the skill's scope.

4. Building a Weekly Update Skill

    Use one `SKILL.md` to turn progress notes into a weekly update with completed work, blockers, and next steps. Check that the update preserves the status recorded in the notes.

5. Building a Document Drafting Skill

    Turn project notes into a brief using a template stored in `assets/`. Check that the draft follows the template and flags missing information.

6. Building a CSV Validation Skill

    Add a script in `scripts/` to check required columns and duplicate IDs. Run it on a valid input and inputs with known problems so readers can verify the results.
