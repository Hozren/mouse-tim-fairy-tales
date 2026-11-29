#!/usr/bin/env python3
"""Validate generated HTML and its local links."""

from __future__ import annotations

import argparse
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse


class LinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []
        self.images: list[tuple[str, str]] = []
        self.language_links = 0
        self.current_languages = 0
        self.story_ids: list[str] = []
        self.edition_ids: list[str] = []
        self.author_links = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if tag in {"a", "link", "script"}:
            value = values.get("href") or values.get("src")
            if value:
                self.links.append(value)
        if tag == "a" and "lang-link" in (values.get("class") or "").split():
            self.language_links += 1
            if values.get("aria-current") == "page":
                self.current_languages += 1
        if "data-story-card" in values:
            self.story_ids.append(values.get("data-story-id") or "")
        if values.get("data-edition"):
            self.edition_ids.append(values["data-edition"] or "")
        if tag == "a" and "github.com/Hozren" in (values.get("href") or ""):
            self.author_links += 1
        if tag == "img":
            source = values.get("src")
            if source:
                self.links.append(source)
                self.images.append((source, values.get("alt", "")))


def local_target(root: Path, page: Path, link: str) -> Path | None:
    parsed = urlparse(link)
    if parsed.scheme or parsed.netloc or link.startswith("#"):
        return None
    target = (page.parent / unquote(parsed.path)).resolve()
    if parsed.path.endswith("/"):
        target /= "index.html"
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path, nargs="?", default=Path("_site"))
    args = parser.parse_args()
    root = args.site.resolve()
    errors: list[str] = []
    pages = sorted(root.rglob("*.html"))
    if not pages:
        errors.append("no HTML pages found")
    for page in pages:
        content = page.read_text(encoding="utf-8")
        parser_ = LinkParser()
        parser_.feed(content)
        if "<title>" not in content or 'name="description"' not in content:
            errors.append(f"missing metadata: {page.relative_to(root)}")
        if parser_.language_links != 3 or parser_.current_languages != 1:
            errors.append(f"invalid language switch in {page.relative_to(root)}")
        if parser_.story_ids and (len(parser_.story_ids) != len(set(parser_.story_ids)) or not all(parser_.story_ids)):
            errors.append(f"duplicate or missing story ids in {page.relative_to(root)}")
        if "/stories/" in page.as_posix() and not parser_.edition_ids:
            errors.append(f"story has no downloadable editions in {page.relative_to(root)}")
        if parser_.author_links == 0:
            errors.append(f"author link missing in {page.relative_to(root)}")
        for source, alt in parser_.images:
            if not alt.strip():
                errors.append(f"empty image alt in {page.relative_to(root)}: {source}")
        for link in parser_.links:
            target = local_target(root, page, link)
            if target and not target.is_relative_to(root):
                errors.append(f"local link escapes site root in {page.relative_to(root)}: {link}")
            elif target and not target.exists():
                errors.append(f"broken link in {page.relative_to(root)}: {link}")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Validated {len(pages)} HTML pages and their local links")


if __name__ == "__main__":
    main()
