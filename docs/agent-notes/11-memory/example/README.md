# Northstar Memory Store Example

This small local component shows how a user-confirmed preference can persist
between separate commands, be retrieved for a later task, updated, and removed.
It demonstrates storage behavior; it does not call a model or decide whether a
natural-language request is relevant to a saved fact.

## Requirements

- Python 3.10 or later
- No third-party packages, API key, or network connection

## Run

Save [`memory_store.py`](memory_store.py) and
[`test_memory_store.py`](test_memory_store.py) from the
[example directory](https://github.com/hey-unclejack/agent101/tree/main/docs/agent-notes/11-memory/example)
in one folder. Open a terminal there and run the commands below in the same
shell on macOS or Linux. The first command creates a temporary directory for a
fresh database. The program then saves a preference the user asked Northstar
to keep.

```bash
DEMO_DIR=$(mktemp -d)
DB_PATH="$DEMO_DIR/northstar-memory.sqlite3"
python3 memory_store.py --db "$DB_PATH" remember \
  --user demo-user \
  --key work_hours \
  --value "daytime preferred" \
  --source "user explicitly asked Northstar to remember this preference"
```

Expected output:

```text
Saved memory: work_hours
```

Start a separate command to retrieve the saved item:

```bash
python3 memory_store.py --db "$DB_PATH" recall \
  --user demo-user \
  --key work_hours
```

The output includes the saved value, its source, and its update time. The
timestamp is generated when you run the command.

To correct it, run `remember` again with the same user and key and the new
value/source. To remove it, run:

```bash
python3 memory_store.py --db "$DB_PATH" forget \
  --user demo-user \
  --key work_hours
rm -r "$DEMO_DIR"
```

The temporary directory keeps this walkthrough isolated from other demo data.
The final command removes that directory and its database file.

## Verify

Run the checks from this directory:

```bash
python3 -m unittest -v
```

The checks confirm that a saved item can be read by a separate command process,
one user's record is not returned for another user, corrections replace the
current value and source, and `forget` removes the record.

## Limitations

The command chooses the memory key explicitly. This is not semantic search,
model inference, or a complete agent. The sample database has no login system,
encryption, expiry policy, or multi-user production controls; `user_id` is only
a scope field in the demo, not authentication.
