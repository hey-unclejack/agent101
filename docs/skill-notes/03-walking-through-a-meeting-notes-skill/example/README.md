# Review the pilot meeting

Give the [meeting notes skill](meeting-notes/SKILL.md) and the [five turns](transcript.txt) to a reader. Ask for decisions and actions. Compare their notes with the [reference answer](notes.txt). As a second exercise, ask for a Japanese translation of all turns. The notes skill should be skipped.

## Check the supplied answer

In this directory use Python 3.10+ with no additional installation, configuration, environment variables, account or network.

```sh
python3 check.py
```

The [checker](check.py) should print `PASS evidence IDs and assignment fields` and `REJECT invented owner at T4`. It makes the second change in memory. Exit status 0 means both outcomes matched. To inspect your own answer saved in the same English format, run `python3 check.py my-notes.txt`. A mismatch exits with status 1.

The check covers this transcript's headings, turn IDs, order and assignment fields. It cannot validate a decision's meaning, judge wording or measure whether a client chose the skill. Review those separately. The command reads only local text, writes nothing and calls no model.
