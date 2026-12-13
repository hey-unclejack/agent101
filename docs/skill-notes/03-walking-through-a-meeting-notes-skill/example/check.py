"""Check evidence and attribution in the five-turn library exercise."""
import re
import sys
from pathlib import Path

EXPECTED = [
    ("Decisions", "T2", []),
    ("Actions", "T3", ["Mei", "Friday"]),
    ("Actions", "T4", ["Unassigned", "Not stated"]),
    ("Actions", "T5", ["Jo", "Not stated"]),
]


def matches(text):
    headings, rows = [], []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line in {"Decisions", "Actions"}:
            headings.append(line)
            continue
        match = re.fullmatch(r"\[(T\d+)\] (.+)", line)
        if not headings or not match:
            return False
        task, *fields = [part.strip() for part in match[2].split("|")]
        if not task:
            return False
        rows.append((headings[-1], match[1], fields))
    return headings == ["Decisions", "Actions"] and rows == EXPECTED


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("notes.txt")
    notes = path.read_text(encoding="utf-8")
    if not matches(notes):
        sys.exit("Check the headings, turn IDs, order, owners and dates.")
    print("PASS evidence IDs and assignment fields")
    if len(sys.argv) == 1:
        if matches(notes.replace("Unassigned", "Lin")):
            sys.exit("Missed the incorrect assignment")
        print("REJECT invented owner at T4")
