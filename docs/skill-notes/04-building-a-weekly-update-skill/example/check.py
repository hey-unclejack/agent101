"""Check which claims use each source in this week's exercise."""
import re
import sys
from collections import Counter
from pathlib import Path

SECTIONS = ["Completed", "Blockers", "Next steps"]
PLACEMENT = Counter([("Completed", "W2"), ("Completed", "W3"),
                     ("Blockers", "W4"), ("Next steps", "W4")])


def matches(text):
    headings, uses = [], []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line in SECTIONS:
            headings.append(line)
            continue
        match = re.fullmatch(r"\[(W\d+)\] \S.*", line)
        if not match or not headings:
            return False
        uses.append((headings[-1], match[1]))
    return headings == SECTIONS and Counter(uses) == PLACEMENT


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("update.txt")
    report = path.read_text(encoding="utf-8")
    if not matches(report):
        sys.exit("Check headings and evidence placement.")
    print("PASS evidence placement")
    if len(sys.argv) == 1:
        lines = report.splitlines()
        blocker = lines.pop(lines.index("Blockers") + 1)
        lines.insert(lines.index("Blockers"), blocker)
        if matches("\n".join(lines)):
            sys.exit("Missed the misplaced blocker")
        print("REJECT blocker under Completed")
