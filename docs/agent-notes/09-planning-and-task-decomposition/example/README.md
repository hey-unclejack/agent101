# TodoWrite Example

This small program shows an application storing and returning the current task
list through a `todo_write` handler. A separate handler reads one fictional
Northstar Books job posting. The demo uses prepared tool requests and a prepared
observation; it does not call a model or a real job board.

## Get the example

Save [todo_write.py](todo_write.py) and [test_todo_write.py](test_todo_write.py) in the same folder, or clone the [repository](https://github.com/hey-unclejack/agent101/tree/main/docs/agent-notes/09-planning-and-task-decomposition/example) and open `docs/agent-notes/09-planning-and-task-decomposition/example`. Run the commands below from that folder.

## Requirements

- Python 3.10 or later
- No packages, credentials, network access, or environment variables
- No installation step is required

## Run

From this directory:

```bash
python3 todo_write.py
```

## Expected behavior

The program prints an initial four-step plan, returns the saved job from a
separate lookup handler, then prints a revised plan that marks the lookup
complete and the missing work schedule as unknown. No application is sent.

Run the checks with:

```bash
python3 -m unittest -v
```

The tests verify plan replacement and rendering, rejection of invalid status
updates without losing the previous state, the one-active-task rule used by
this sequential example, and the separation between planning and job lookup.

## Limitations

The prepared requests stand in for tool requests from a model. They let the
reader verify the application's handler, but do not test whether a live model
creates a useful plan, chooses a tool, or reports progress accurately. The
task list lives only in memory, and the example does not draft or submit an
application. A `completed` status is not proof that the underlying work was
successful.
