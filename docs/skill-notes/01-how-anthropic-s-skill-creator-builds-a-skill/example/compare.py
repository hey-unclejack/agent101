"""Show the rule change and the author's expected reports, without a model."""

import json
from difflib import unified_diff
from pathlib import Path

example = Path(__file__).resolve().parent
skill = example / "issue-brief"
draft = example / "draft" / skill.name / "SKILL.md"
revision = skill / "SKILL.md"

changes = unified_diff(
    draft.read_text(encoding="utf-8").splitlines(keepends=True),
    revision.read_text(encoding="utf-8").splitlines(keepends=True),
    fromfile="draft",
    tofile="revision",
    n=1,
)
print("".join(changes))

cases = json.loads((skill / "evals" / "evals.json").read_text(encoding="utf-8"))
for case in cases["evals"]:
    print(f"Case {case['id']} — {case['prompt']}")
    print("Expected report")
    print(case["expected_output"], end="\n\n")
