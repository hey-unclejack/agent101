# Inspect the issue report skill

The two versions document one author's edit. Compare the [draft](draft/issue-brief/SKILL.md) with the [revision](issue-brief/SKILL.md) and read the [two test cases](issue-brief/evals/evals.json). Both messages mention Chrome. Only the first customer says they used it.

The site displays the body of each Markdown file. The [chapter](../index.md) shows each whole file, including its name and description.

## Compare the files locally

Use Python 3.10 or newer with its standard library. No package installation, account, key, environment variables or network connection are needed. From this `example/` directory, run the [comparison](compare.py).

```sh
python3 compare.py
```

Check the lines starting with `-` and `+`. The change should be confined to the Environment instruction. The two expected reports should agree on the action and the blank page. The first should list Chrome and the second should say “Not stated”. These are expectations written by the author. The [case file](issue-brief/evals/evals.json) represents the initial test design, before adding individual checks.

This is a read-only comparison of fictional examples. The `draft/` snapshot and `compare.py` are teaching aids. They sit outside the revised `issue-brief/` folder. The command displays differences and expectations for inspection. It does not run Claude, grade a response, test skill selection, create a package or submit a ticket. It writes no files.
