# A correction that survives a new request

Use Python 3.10+ in this directory. There are no packages to install, credentials,
environment variables, network calls or paid services.

```sh
python3 evolve.py
python3 evolve.py --approve
python3 -B -m unittest -v
```

Both runs copy the [skill](issue-brief/SKILL.md) to a new temporary directory.
The [program](evolve.py) reads the [role list](issue-brief/references/environment.json)
and [labeled cases](cases.json). Compare the retry and tablet outputs. A loses
the tablet. B includes it, reports Edge for the held-back case and is eligible.

The first command keeps v1. The second simulates approval, writes B to v2,
reloads the active version for a new request and prints Safari. The rollback
drill restores v1 and prints Chrome, Safari. Each run cleans up its temporary
copies. The [tests](test_evolve.py) also cover a failed check and a change
that fixes nothing.

Only the Environment field is computed. The ordered facts are manually labeled,
with one role per distinct value. The program uses the accepted answers to
infer a set of roles. It does not interpret emails, execute Markdown, test an
LLM or manage an installed skill. The approval flag models a choice within
this exercise. It is not an authorization service.
