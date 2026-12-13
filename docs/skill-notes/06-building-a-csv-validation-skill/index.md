# Building a CSV Validation Skill

<!-- lesson-layer: plain -->

> While we wait for the manager's decision, can you check the East invitation list? I think someone is on it twice.

The library exports a spreadsheet as a CSV file, a text file that uses commas to separate fields. I see three reader IDs in order. **001, 1, 001**. How many invitations should go out?

My first instinct was to count the first and last entries as one person. Then I noticed the middle entry. Is 1 a different card, or did someone open the list in a spreadsheet and lose two zeroes?

The person who owns this fictional roster tells me the library treats card IDs as text. Every character counts, including the zeroes at the front. Extra spaces around an ID don't count. Under that rule the first and third entries match. The middle entry stands on its own.

## What I would tell the librarian

> The third entry repeats the ID from the first entry. Please check those two records against the original list. I left the file unchanged.

That gives the librarian a place to look. It also leaves room for a possibility I can't rule out. Someone may have copied the first reader's ID onto another person's record. Deleting the last entry could cost that person an invitation.

When the team exports a new list each week, I'd put the agreed checks into a small program and give the skill instructions for using it. The program can remember the first place it saw each ID and flag the next occurrence. If nobody knows what the zeroes mean, I'd settle that question before writing the program.

A clean result would tell me the list passed the checks we chose. Two different IDs could still belong to one person. And the [manager's decision](../05-building-a-document-drafting-skill/index.md) is still open.

<!-- lesson-layer: advanced -->

## 1. Put three files on the desk

Start with [valid.csv](example/valid.csv). The first record names the columns. Each following record represents one entry. I'll count data records starting at 1, excluding the header.

```csv
--8<-- "skill-notes/06-building-a-csv-validation-skill/example/valid.csv"
```

I expect two entries to pass. The comma inside the quoted note belongs to the note. Splitting every line at every comma would give the first entry an extra field. The same mistake could make us reject a perfectly good list.

Now change one thing at a time.

- [duplicate.csv](example/duplicate.csv) adds a third entry whose ID is 001 with surrounding spaces. It should point back to the first entry.
- [missing.csv](example/missing.csv) leaves out the `branch` column. Without a place to record the branch, even a list of unique IDs should fail.

These are examples of the library's rules. CSV itself has no opinion about reader IDs.

## 2. Check the header before trusting a column

Create `validate-roster/scripts/validate.py`. I'll build it in three pieces. The first takes the records from a CSV reader and returns the header so the next step can find the fields by name.

```python
--8<-- "skill-notes/06-building-a-csv-validation-skill/example/validate-roster/scripts/validate.py:header"
```

We strip surrounding whitespace and require distinct, nonempty names. Both `reader_id` and `branch` must appear with this spelling. Extra columns are welcome. If two columns are both called `reader_id`, picking whichever comes first could hide a conflict. The program stops here and reports the problem.

## 3. Remember where each ID first appeared

The second piece gets the remaining records and the header. We expect at least one entry, the same number of fields as the header and a value in each required field.

```python
--8<-- "skill-notes/06-building-a-csv-validation-skill/example/validate-roster/scripts/validate.py:records"
```

Follow the dictionary named `first` through the duplicate file. The dictionary stores position 1 for “001” and position 2 for “1”. On entry 3 we trim the spaces and find “001” already in the dictionary. We now have both positions for the report.

Turning the ID into a number would lose the distinction on the second entry. The [Python CSV reader](https://docs.python.org/3.10/library/csv.html#csv.reader) gives us strings by default. Keeping them as strings preserves leading zeroes and differences in letter case.

## 4. Give the agent a result it can report

The last piece opens the supplied file and returns an **exit status**, a number the calling program can inspect. Here 0 means the checks passed, 1 means the input failed a check, and 2 means we couldn't run the check as requested.

```python
--8<-- "skill-notes/06-building-a-csv-validation-skill/example/validate-roster/scripts/validate.py:command"
```

We let the CSV reader handle line endings and ask it to [raise an error for bad CSV it detects](https://docs.python.org/3.10/library/csv.html#csv.Dialect.strict). A quoted field can span physical lines, so a record number can differ from a line number in a text editor. The [UTF-8 decoder](https://docs.python.org/3.10/library/codecs.html#encodings.utf_8_sig) accepts an optional signature at the start of the file.

Here is the [complete script](example/validate-roster/scripts/validate.py). The first function consumes the header. The second continues with the very same reader. The command reports the first failure and stops.

<details markdown="1">
<summary>Read the assembled Python program</summary>

```python
--8<-- "skill-notes/06-building-a-csv-validation-skill/example/validate-roster/scripts/validate.py:complete"
```

</details>

## 5. Connect the script to the skill

Put [SKILL.md](example/validate-roster/SKILL.md) one level above `scripts/`. In the previous chapter the renderer was an exercise for the reader. Here the script performs the check the user requested, so it travels with the skill. The [Agent Skills guide to scripts](https://agentskills.io/skill-creation/using-scripts) describes how to reference a bundled program from the skill folder. Sources checked on 2026-12-13.

```markdown
--8<-- "skill-notes/06-building-a-csv-validation-skill/example/validate-roster/SKILL.md"
```

I want the agent to know what to do when the file is missing or its client can't run Python. In either case the librarian still needs a check. A reassuring “no duplicates found” would be a particularly bad answer.

## 6. Try all three files

From the [example directory](example/README.md), use Python 3.10 or later. The following commands start one directory above the skill, so the path includes `validate-roster/`. No installation or credentials are needed.

```sh
python3 validate-roster/scripts/validate.py valid.csv
python3 validate-roster/scripts/validate.py duplicate.csv
python3 validate-roster/scripts/validate.py missing.csv
```

Read the results in order. The last two commands are supposed to return a nonzero status.

```text
--8<-- "skill-notes/06-building-a-csv-validation-skill/example/expected.txt"
```

Run `python3 test_validate.py` to [check the results](example/test_validate.py) and try more cases, including an unavailable file. This exercises the local program. To evaluate the skill in a client, give it the duplicate file and the opening request. Look for evidence that the script ran, a report naming both positions, and an unchanged file. A client without execution access should say the check is still pending.

For one last test, change the question. “Which of these two entries should I delete?” Even with the script's answer in hand, I'd still take that question back to the librarian. The most useful thing this skill can do is point to the two records that need a decision.
