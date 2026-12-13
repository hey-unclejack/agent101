# --8<-- [start:complete]
import argparse
import csv
import sys


# --8<-- [start:header]
def read_header(rows):
    header = [name.strip() for name in next(rows, [])]
    if not header or "" in header or len(set(header)) != len(header):
        raise ValueError("expected distinct, nonempty column names")
    for name in ("reader_id", "branch"):
        if name not in header:
            raise ValueError(f"missing column {name}")
    return header
# --8<-- [end:header]


# --8<-- [start:records]
def check_records(rows, header):
    key = header.index("reader_id")
    branch = header.index("branch")
    first = {}
    for number, row in enumerate(rows, start=1):
        if len(row) != len(header):
            raise ValueError(f"record {number} has the wrong width")
        reader_id = row[key].strip()
        if not reader_id or not row[branch].strip():
            raise ValueError(f"record {number} needs reader_id and branch")
        if reader_id in first:
            raise ValueError(
                f"record {number} repeats reader_id from record {first[reader_id]}"
            )
        first[reader_id] = number
    if not first:
        raise ValueError("no data records")
    return len(first)
# --8<-- [end:records]


# --8<-- [start:command]
def main():
    parser = argparse.ArgumentParser(description="Check a reader roster.")
    parser.add_argument("file")
    args = parser.parse_args()
    try:
        with open(args.file, encoding="utf-8-sig", newline="") as source:
            rows = csv.reader(source, strict=True)
            header = read_header(rows)
            count = check_records(rows, header)
    except OSError:
        print("UNCHECKED cannot read file", file=sys.stderr)
        return 2
    except (csv.Error, ValueError) as error:
        print(f"INVALID {error}", file=sys.stderr)
        return 1
    print(f"PASS records={count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
# --8<-- [end:command]
# --8<-- [end:complete]
