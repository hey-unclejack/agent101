"""Build a reading index for each language from the published navigation."""
import json
from pathlib import Path
import re

from mkdocs.plugins import event_priority

REQUIRED_PAGE = re.compile(r"^(agent-notes|skill-notes)/\d{2}-[^/]+/$")
OPTIONAL_PAGE = re.compile(r"^agent-notes/\d{2}-[^/]+/advanced-[^/]+/$")
LOCALIZED_ROOT = "zh-TW/"


@event_priority(-110)
def on_post_build(config):
    # Skip i18n’s recursive build. The outer build sees the merged index.
    if config.plugins["i18n"].building:
        return

    published = {
        source.removesuffix("index.md") if source.endswith("/index.md") else source.removesuffix(".md") + "/"
        for group in config.nav if isinstance(group, dict)
        for series in ("Agent Notes", "Skill Notes")
        for item in group.get(series, [])
        for source in item.values()
    }

    search_path = Path(config.site_dir) / "search" / "search_index.json"
    index = json.loads(search_path.read_text(encoding="utf-8"))
    english, localized = [], []
    for entry in index["docs"]:
        location = entry["location"]
        is_localized = location.startswith(LOCALIZED_ROOT)
        location = location.removeprefix(LOCALIZED_ROOT)
        page, _, anchor = location.partition("#")
        if page not in published:
            continue

        record = {**entry, "location": location}
        # A chapter title is a better entry point than a section with the same words.
        if REQUIRED_PAGE.fullmatch(page) and not anchor:
            record["boost"] = 3
        (localized if is_localized else english).append(record)

    for path, records in (
        (search_path, english),
        (search_path.parent.parent / LOCALIZED_ROOT / "search" / search_path.name, localized),
    ):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({**index, "docs": records}, ensure_ascii=False), encoding="utf-8")


def on_page_context(context, page, config, nav):
    """Find the required neighbors and optional readings for this lesson."""
    lesson = page.url.removeprefix(LOCALIZED_ROOT)
    if page not in nav.pages or not (REQUIRED_PAGE.fullmatch(lesson) or OPTIONAL_PAGE.fullmatch(lesson)):
        return

    series = lesson.split("/", 1)[0]
    chapters = [
        entry for entry in nav.pages
        if (path := entry.url.removeprefix(LOCALIZED_ROOT)).startswith(f"{series}/")
        and REQUIRED_PAGE.fullmatch(path)
    ]
    parent_url = page.url if REQUIRED_PAGE.fullmatch(lesson) else page.url.rsplit("/", 2)[0] + "/"
    position = next(i for i, entry in enumerate(chapters) if entry.url == parent_url)
    context["notes_navigation"] = {
        "parent": chapters[position],
        "previous": chapters[position - 1] if position > 0 else None,
        "following": chapters[position + 1] if position + 1 < len(chapters) else None,
        "companions": [
            entry for entry in nav.pages if entry != page and entry.url.startswith(parent_url)
            and OPTIONAL_PAGE.fullmatch(entry.url.removeprefix(LOCALIZED_ROOT))
        ],
    }
    return context
