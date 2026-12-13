# Check a weekly update

The reusable [skill](weekly-update/SKILL.md) consists of one file. The rest of this directory is practice material. Ask for a weekly update from the [progress log](week.txt) before looking at the [reference update](update.txt). In the report, check that the draft has been written and sending is still blocked.

Use Python 3.10+ from this directory. The [optional checker](check.py) uses the standard library. No installation, model, service, credentials or environment variables are needed.

```sh
python3 check.py
```

Expect `PASS evidence placement` and `REJECT blocker under Completed`. Exit status 0 means the sample passed and the altered copy failed. The altered copy exists only in memory. To check another answer in this exact English format, run `python3 check.py my-update.txt`. A placement mismatch exits with status 1.

Only the headings, order of headings and counts of evidence IDs per heading are tested. The checker cannot verify the meaning of the sentences. A swapped pair of W4 sentences could pass. Compare both with the source yourself. There are no file writes or live selection tests.
