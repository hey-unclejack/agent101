# --8<-- [start:complete]
"""Change a field rule in an isolated copy. No model or installed skill is used."""

import argparse
import json
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
RULE = Path("issue-brief/references/environment.json")


# --8<-- [start:select]
def select(roles, facts):
    return [value for value, role in facts.items() if role in roles]
# --8<-- [end:select]


# --8<-- [start:learn]
def learn(examples):
    return {case["facts"][value]
            for case in examples for value in case["expected"]}
# --8<-- [end:learn]


def matches(roles, case):
    return select(roles, case["facts"]) == case["expected"]


# --8<-- [start:accept]
def acceptable(old, proposal, correction, checks):
    return (not matches(old, correction)
            and matches(proposal, correction)
            and all(matches(proposal, case) for case in checks))
# --8<-- [end:accept]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def display(roles, case):
    return ", ".join(select(roles, case["facts"])) or "Not stated"


def demonstrate(root, approved):
    data = read(HERE / "cases.json")
    issue = data["retry"]
    previous = [data["tablet"], data["guess"]]
    copytree(HERE / "issue-brief", root / "v1/issue-brief")
    active = root / "active"
    active.write_text("v1", encoding="utf-8")
    old = read(root / "v1" / RULE)
    first = learn([issue])
    missed = [case for case in previous if not matches(first, case)]
    second = learn([issue, *missed])

    for label, rule in [("v1", old), ("A", first), ("B", second)]:
        print(label, sorted(rule), "retry =", display(rule, issue),
              "| tablet =", display(rule, data["tablet"]))
    checks = [*previous, data["holdout"]]
    print("B holdout =", display(second, data["holdout"]))
    passed = acceptable(old, second, issue, checks)
    print("B eligible =", passed)
    if passed and approved:
        copytree(root / "v1", root / "v2")
        (root / "v2" / RULE).write_text(json.dumps(sorted(second)), encoding="utf-8")
        active.write_text("v2", encoding="utf-8")

    def new_request():
        version = active.read_text(encoding="utf-8")
        print("active =", version, "| next =", display(read(root / version / RULE), data["next"]))

    new_request()
    if passed and approved:
        print("Rollback drill")
        active.write_text("v1", encoding="utf-8")
        new_request()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--approve", action="store_true", help="simulate approval and rollback")
    args = parser.parse_args()
    with TemporaryDirectory() as work:
        demonstrate(Path(work), args.approve)
# --8<-- [end:complete]
