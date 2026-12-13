---
name: validate-roster
description: >-
  Check a library roster CSV for required reader_id and branch
  columns, missing values and repeated reader IDs. Use when
  reviewing a list before invitations. Skip identity matching,
  file repair and sending.
---

# Check a roster

Ask for one local roster file if missing. Use this check when
IDs are case-sensitive text, leading zeroes matter and surrounding
whitespace can be ignored. Confirm the rule if in doubt.

Use Python 3.10+ and the bundled [validator](scripts/validate.py).
From this skill folder, pass the absolute path of the supplied
file as one argument. With ROSTER set to that path, run

    python3 scripts/validate.py -- "$ROSTER"

Read the exit status and the message.

- 0 — Report the number of records that passed these checks.
- 1 — Report the first problem and ask the list owner to review it.
  For duplicates give both data record numbers, counting from 1
  after the header. A quoted field can span multiple lines.
- 2 — Explain that the check could not run and ask for a usable
  file or path. If execution is unavailable or fails unexpectedly,
  say the check is pending.

Leave the original untouched. Do not infer who the reader is,
approve invitations or send them.
