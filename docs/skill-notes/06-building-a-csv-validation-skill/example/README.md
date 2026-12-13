# Validate a library roster

The reusable skill consists of [SKILL.md](validate-roster/SKILL.md) and its [validator](validate-roster/scripts/validate.py). Keep both inside `validate-roster/`. Everything else here is practice material using fictional IDs.

From this directory use Python 3.10+ and the standard library. No package installation, credentials, environment variables, network or model calls are needed for the commands below. Run the commands separately so you can see each result.

```sh
python3 validate-roster/scripts/validate.py valid.csv
python3 validate-roster/scripts/validate.py duplicate.csv
python3 validate-roster/scripts/validate.py missing.csv
python3 test_validate.py
```

Compare the first three messages with [expected.txt](expected.txt) in order. The [clean file](valid.csv) passes with 2 entries and exit status 0. The [repeated ID](duplicate.csv) and [missing column](missing.csv) cases intentionally stop with status 1 and write the first problem to standard error. A file that cannot be opened gives status 2. The [test suite](test_validate.py) expects these outcomes, checks file contents and runs extra cases using temporary files. Expect `OK` and status 0 from the tests.

The input is a comma-separated UTF-8 file with an optional initial byte order mark. Header names must be unique and nonempty after trimming. Required columns are `reader_id` and `branch` in either order. Extra columns are allowed. At least one data record must follow. Every record must match the header width and have both required values. A blank record fails. IDs are unique across the file after trimming surrounding whitespace. Case and leading zeroes matter.

The validator deals with small local files. It keeps one entry in memory per unique ID and uses the Python CSV parser's default field size limit. It cannot check whether a branch exists or two IDs describe the same person. It neither changes the roster nor authorizes invitations. To use the skill in a client, check that it can run the script before relying on the report.
