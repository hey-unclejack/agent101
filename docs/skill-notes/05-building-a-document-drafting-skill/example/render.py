"""Check the layout of a decision brief made from supplied values."""

import json
from pathlib import Path
from string import Template

HERE = Path(__file__).resolve().parent


def main():
    template = Template(
        (HERE / "decision-brief/assets/brief-template.txt").read_text(encoding="utf-8")
    )
    fields = json.loads((HERE / "fields.json").read_text(encoding="utf-8"))
    expected = (HERE / "draft.txt").read_text(encoding="utf-8")
    rendered = template.substitute(fields)
    if rendered != expected:
        raise SystemExit("FAIL rendered brief differs from draft.txt")
    print(rendered)
    print("PASS template matches draft.txt")

    incomplete = fields.copy()
    del incomplete["owner"]
    try:
        template.substitute(incomplete)
    except KeyError as missing:
        if missing.args != ("owner",):
            raise
        print("REJECT missing owner slot")
    else:
        raise SystemExit("FAIL an unfilled owner slot was accepted")


if __name__ == "__main__":
    main()
