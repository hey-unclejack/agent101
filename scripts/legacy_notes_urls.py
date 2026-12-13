"""Keep links to Agent Notes that were shared before the directory move."""

from html import escape
import json
from pathlib import Path, PurePosixPath
from posixpath import relpath
from shutil import copyfile
from urllib.parse import quote, urljoin

from mkdocs.plugins import event_priority


def write_redirect(destination: Path, target: str, canonical: str, locale: str) -> None:
    if locale == "zh-TW":
        title = "Agent 筆記已移動"
        link = "前往新網址"
    else:
        title = "Agent Notes has moved"
        link = "Open the new address"

    # Keep search terms and deep links when the browser runs JavaScript.
    destination.write_text(
        f"""<!doctype html>
<html lang="{locale}">
<head>
  <meta charset="utf-8">
  <title>{title}</title>
  <link rel="canonical" href="{escape(canonical, quote=True)}">
  <meta name="robots" content="noindex">
  <script>location.replace({json.dumps(target)} + location.search + location.hash);</script>
  <noscript><meta http-equiv="refresh" content="0; url={escape(target, quote=True)}"></noscript>
</head>
<body><a href="{escape(target, quote=True)}">{link}</a></body>
</html>
""",
        encoding="utf-8",
    )


@event_priority(-120)
def on_post_build(config) -> None:
    if config.plugins["i18n"].building:
        return

    site = Path(config.site_dir)
    for locale, prefix in (("en", PurePosixPath(".")), ("zh-TW", PurePosixPath("zh-TW"))):
        new_root = prefix / "agent-notes"
        old_root = prefix / "sections"
        for source in (site / new_root).rglob("*"):
            if not source.is_file():
                continue
            relative = source.relative_to(site / new_root)
            old_path = (prefix if relative.parts[0] == "outline" else old_root) / relative
            destination = site / old_path
            destination.parent.mkdir(parents=True, exist_ok=True)

            if source.suffix == ".html":
                new_path = new_root / relative
                # Directory URLs are canonical for MkDocs index files.
                directory = new_path.name == "index.html"
                new_url = new_path.parent if directory else new_path
                suffix = "/" if directory else ""
                target = quote(relpath(new_url, start=old_path.parent)) + suffix
                canonical = urljoin(config.site_url, quote(new_url.as_posix()) + suffix)
                write_redirect(destination, target, canonical, locale)
            else:
                # Old code and asset URLs must still return the downloadable file.
                copyfile(source, destination)
