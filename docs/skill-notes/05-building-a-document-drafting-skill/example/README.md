# Check the layout of a decision brief

Keep the [skill file](decision-brief/SKILL.md) and [template](decision-brief/assets/brief-template.txt) together inside `decision-brief/`. The remaining files are for the exercise. Draft a brief for the manager from the [project notes](project.txt). Check that you can distinguish the proposed sender and deadline from the author of the first draft and the planned inspection date. Both questions about sending remain open.

Use Python 3.10+ from this directory. The [renderer](render.py) uses the standard library. No installation, credentials, environment variables, model or network access are required.

```sh
python3 render.py
```

The script fills the template from the hand-written [field map](fields.json) and compares it with the [saved draft](draft.txt). Expect the brief, then `PASS template matches draft.txt` and `REJECT missing owner slot`. Exit status 0 means the draft matched and removing the owner key in memory caused substitution to fail as expected. A mismatch exits with an error. The script writes no files.

The renderer never reads the project notes or invokes a skill. A false claim copied into both the field map and the saved draft could pass. Review each claim against the notes separately. Nothing is approved or sent.
