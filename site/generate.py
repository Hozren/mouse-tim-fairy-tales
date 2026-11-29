#!/usr/bin/env python3
"""Generate the static GitHub Pages catalog from generated/*/book.json."""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import shutil
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from PIL import Image


SLUG_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
DISCLAIMER = (
    "Неофициальная творческая работа. Проект не связан с издателем и не является "
    "официальным продолжением серии. Права на оригинальных персонажей принадлежат правообладателям."
)


@dataclass(frozen=True)
class Story:
    slug: str
    title: str
    language: str
    language_label: str
    audience: str
    audience_label: str
    summary: str
    cover: Path
    scenes: list[dict[str, Any]]
    order: int
    release: dict[str, str]


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def load_releases(repository: str, token: str | None) -> list[dict[str, Any]]:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "mouse-tim-pages-builder"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(
        f"https://api.github.com/repos/{repository}/releases?per_page=100",
        headers=headers,
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def release_links(slug: str, repository: str, releases: list[dict[str, Any]]) -> dict[str, str]:
    fallback = f"https://github.com/{repository}/releases"
    prefix = f"story-{slug}-"
    release = next(
        (
            item
            for item in releases
            if item.get("tag_name", "").startswith(prefix)
            and not item.get("draft")
            and not item.get("prerelease")
        ),
        None,
    )
    if not release:
        return {"page": fallback}
    links = {"page": release.get("html_url", fallback)}
    for asset in release.get("assets", []):
        name = asset.get("name", "")
        if name == f"{slug}.epub":
            links["epub"] = asset["browser_download_url"]
        elif name == f"{slug}.pdf":
            links["pdf"] = asset["browser_download_url"]
    return links


def load_stories(root: Path, repository: str, releases: list[dict[str, Any]]) -> list[Story]:
    stories: list[Story] = []
    for book_path in sorted((root / "generated").glob("*/book.json")):
        data = json.loads(book_path.read_text(encoding="utf-8"))
        slug = book_path.parent.name
        if not SLUG_RE.fullmatch(slug) or data.get("slug") != slug:
            raise ValueError(f"invalid or mismatched slug: {book_path}")
        cover = book_path.parent / data["cover"]
        if not cover.is_file():
            raise FileNotFoundError(f"cover not found: {cover}")
        scenes = data.get("scenes") or []
        if not scenes:
            raise ValueError(f"story has no scenes: {book_path}")
        site = data.get("site", {})
        language = data.get("language", "ru").lower()
        language_key = "sr" if language.startswith("sr") else "ru"
        audience = site.get("audience", "children")
        if audience not in {"children", "adults"}:
            raise ValueError(f"unsupported audience in {book_path}: {audience}")
        stories.append(
            Story(
                slug=slug,
                title=data["title"],
                language=language_key,
                language_label="Српски" if language_key == "sr" else "Русский",
                audience=audience,
                audience_label="Взрослая пародия" if audience == "adults" else "Для детей",
                summary=site.get("summary", "Иллюстрированная история о мышонке Тиме и его семье."),
                cover=cover,
                scenes=scenes,
                order=int(site.get("order", 1000)),
                release=release_links(slug, repository, releases),
            )
        )
    return sorted(stories, key=lambda item: (item.order, item.title.casefold()))


def save_webp(source: Path, destination: Path, width: int, quality: int = 82) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(source) as image:
        image.thumbnail((width, width * 2), Image.Resampling.LANCZOS)
        if image.mode not in ("RGB", "RGBA"):
            image = image.convert("RGB")
        image.save(destination, "WEBP", quality=quality, method=6)


def head(title: str, description: str, css_path: str, canonical: str, image_url: str | None = None) -> str:
    image_meta = f'<meta property="og:image" content="{esc(image_url)}">' if image_url else ""
    return f"""<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#fffaf1">
  <meta name="description" content="{esc(description)}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:url" content="{esc(canonical)}">
  {image_meta}
  <link rel="canonical" href="{esc(canonical)}">
  <link rel="stylesheet" href="{esc(css_path)}">
  <title>{esc(title)}</title>
</head>"""


def header(home: str) -> str:
    return f"""<a class="skip-link" href="#main">Перейти к содержанию</a>
<header class="site-header">
  <nav class="nav shell" aria-label="Основная навигация">
    <a class="brand" href="{home}"><span class="brand-mark" aria-hidden="true">Т</span><span>Истории про Тима</span></a>
    <span class="nav-note">Неофициальные иллюстрированные сказки</span>
  </nav>
</header>"""


def footer(home: str, repository: str) -> str:
    return f"""<footer class="site-footer">
  <div class="footer-inner shell">
    <p>Неофициальный творческий проект · {datetime.now(UTC).year}</p>
    <p><a href="https://github.com/{esc(repository)}">Исходники на GitHub</a> · <a href="{home}">Все сказки</a></p>
  </div>
</footer>"""


def index_page(stories: list[Story], base_url: str, repository: str) -> str:
    cards = []
    for story in stories:
        cards.append(f"""<article class="story-card" data-story-card data-language="{story.language}" data-audience="{story.audience}">
  <a class="story-cover" href="stories/{story.slug}/" tabindex="-1" aria-hidden="true">
    <img src="assets/covers/{story.slug}-560.webp" srcset="assets/covers/{story.slug}-560.webp 560w, assets/covers/{story.slug}-900.webp 900w" sizes="(max-width: 650px) 100vw, (max-width: 900px) 50vw, 33vw" width="560" height="840" alt="Обложка: {esc(story.title)}" loading="lazy">
  </a>
  <div class="story-body">
    <div class="story-tags"><span class="tag">{story.language_label}</span><span class="tag">{story.audience_label}</span><span class="tag">{len(story.scenes)} сцен</span></div>
    <h3>{esc(story.title)}</h3>
    <p>{esc(story.summary)}</p>
    <a class="card-link" href="stories/{story.slug}/" aria-label="Открыть сказку «{esc(story.title)}»">Открыть сказку</a>
  </div>
</article>""")
    description = "Каталог новых неофициальных иллюстрированных сказок про мышонка Тима."
    return f"""{head('Истории про мышонка Тима', description, 'assets/styles.css', base_url)}
<body>
{header('./')}
<main id="main">
  <section class="hero">
    <div class="hero-inner shell">
      <p class="eyebrow">Домашняя библиотека</p>
      <h1>Истории про мышонка Тима</h1>
      <p class="hero-lead">Новые иллюстрированные истории для совместного чтения. Выберите обложку, загляните внутрь и скачайте готовую книгу в EPUB или PDF.</p>
      <div class="hero-meta"><span class="pill">{len(stories)} книг</span><span class="pill">EPUB и PDF</span><span class="pill">Бесплатно</span></div>
    </div>
  </section>
  <section class="catalog shell" aria-labelledby="catalog-title">
    <div class="section-head">
      <div><p class="eyebrow">Каталог</p><h2 id="catalog-title">Выберите историю</h2><p>Каждая новая сборка автоматически появляется здесь.</p></div>
      <div class="filters" aria-label="Фильтр каталога">
        <button class="filter" type="button" data-filter="all" aria-pressed="true">Все</button>
        <button class="filter" type="button" data-filter="children" aria-pressed="false">Детские</button>
        <button class="filter" type="button" data-filter="adults" aria-pressed="false">Для взрослых</button>
        <button class="filter" type="button" data-filter="sr" aria-pressed="false">На српском</button>
      </div>
    </div>
    <div class="story-grid">{''.join(cards)}</div>
    <p class="empty" data-empty hidden>В этой категории пока нет сказок.</p>
  </section>
</main>
{footer('./', repository)}
<script src="assets/app.js" defer></script>
</body>
</html>
"""


def download_buttons(story: Story) -> str:
    buttons = []
    if story.release.get("epub"):
        buttons.append(f'<a class="button primary" href="{esc(story.release["epub"])}">Скачать EPUB</a>')
    if story.release.get("pdf"):
        buttons.append(f'<a class="button" href="{esc(story.release["pdf"])}">Скачать PDF</a>')
    if not buttons:
        buttons.append(f'<a class="button primary" href="{esc(story.release["page"])}">Открыть файлы книги</a>')
    return "".join(buttons)


def story_page(story: Story, base_url: str, repository: str) -> str:
    story_url = f"{base_url}stories/{story.slug}/"
    cover_url = f"{base_url}assets/covers/{story.slug}-900.webp"
    previews = []
    for index, scene in enumerate(story.scenes[:3], start=1):
        paragraphs = "".join(f"<p>{esc(text)}</p>" for text in scene.get("paragraphs", [])[:3])
        previews.append(f"""<article class="scene">
  <img src="../../assets/previews/{story.slug}-{index:02d}.webp" width="760" height="507" alt="{esc(scene.get('alt', f'Иллюстрация к сцене {index}'))}" loading="lazy">
  <div><p class="scene-label">Сцена {index:02d}</p><div class="scene-copy">{paragraphs}</div></div>
</article>""")
    json_ld = json.dumps(
        {
            "@context": "https://schema.org",
            "@type": "Book",
            "name": story.title,
            "inLanguage": "sr-Cyrl" if story.language == "sr" else "ru",
            "description": story.summary,
            "image": cover_url,
            "url": story_url,
            "isFamilyFriendly": story.audience == "children",
        },
        ensure_ascii=False,
    ).replace("</", "<\\/")
    return f"""{head(story.title, story.summary, '../../assets/styles.css', story_url, cover_url)}
<body>
{header('../../')}
<main id="main" class="detail-main shell">
  <nav class="breadcrumbs" aria-label="Хлебные крошки"><a href="../../">Все сказки</a> <span aria-hidden="true">/</span> {esc(story.title)}</nav>
  <section class="book-hero">
    <picture class="detail-cover"><img src="../../assets/covers/{story.slug}-900.webp" width="900" height="1350" alt="Обложка: {esc(story.title)}"></picture>
    <div class="detail-copy">
      <p class="eyebrow">{story.audience_label}</p>
      <h1>{esc(story.title)}</h1>
      <p class="detail-summary">{esc(story.summary)}</p>
      <div class="detail-meta"><span class="pill">{story.language_label}</span><span class="pill">{len(story.scenes)} сцен</span><span class="pill">EPUB · PDF</span></div>
      <div class="actions">{download_buttons(story)}</div>
      <p class="release-note"><a href="{esc(story.release['page'])}">Версия и файлы на GitHub Releases</a></p>
    </div>
  </section>
  <section class="preview-section" aria-labelledby="preview-title">
    <div class="preview-intro"><p class="eyebrow">Заглянуть внутрь</p><h2 id="preview-title">Начало истории</h2><p>Первые три сцены книги. Полная версия с иллюстрациями доступна в EPUB и PDF.</p></div>
    <div class="scene-list">{''.join(previews)}</div>
  </section>
  <aside class="disclaimer">{esc(DISCLAIMER)}</aside>
</main>
{footer('../../', repository)}
<script type="application/ld+json">{json_ld}</script>
</body>
</html>
"""


def build(root: Path, output: Path, repository: str, base_url: str, fetch_releases: bool) -> None:
    protected = {Path("/").resolve(), Path.home().resolve(), root.resolve()}
    if output.resolve() in protected:
        raise ValueError(f"refusing unsafe output directory: {output}")
    releases: list[dict[str, Any]] = []
    if fetch_releases:
        try:
            releases = load_releases(repository, os.getenv("GITHUB_TOKEN"))
        except (OSError, urllib.error.URLError, json.JSONDecodeError) as error:
            print(f"warning: GitHub Releases unavailable, using releases page fallback: {error}", file=sys.stderr)
    stories = load_stories(root, repository, releases)
    if not stories:
        raise ValueError("no generated stories found")
    if output.exists():
        shutil.rmtree(output)
    (output / "assets").mkdir(parents=True)
    shutil.copytree(root / "site" / "static", output / "assets", dirs_exist_ok=True)
    for story in stories:
        save_webp(story.cover, output / "assets" / "covers" / f"{story.slug}-560.webp", 560)
        save_webp(story.cover, output / "assets" / "covers" / f"{story.slug}-900.webp", 900)
        for index, scene in enumerate(story.scenes[:3], start=1):
            source = story.cover.parent.parent / scene["image"]
            if not source.is_file():
                raise FileNotFoundError(f"scene image not found: {source}")
            save_webp(source, output / "assets" / "previews" / f"{story.slug}-{index:02d}.webp", 760, 80)
        detail_dir = output / "stories" / story.slug
        detail_dir.mkdir(parents=True)
        (detail_dir / "index.html").write_text(story_page(story, base_url, repository), encoding="utf-8")
    (output / "index.html").write_text(index_page(stories, base_url, repository), encoding="utf-8")
    (output / ".nojekyll").touch()
    (output / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {base_url}sitemap.xml\n", encoding="utf-8")
    urls = [base_url, *(f"{base_url}stories/{story.slug}/" for story in stories)]
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(
        f"<url><loc>{esc(url)}</loc></url>" for url in urls
    ) + "</urlset>\n"
    (output / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    print(f"Generated {len(stories)} stories in {output}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, default=Path("_site"))
    parser.add_argument("--repository", default="Hozren/mouse-tim-fairy-tales")
    parser.add_argument("--base-url", default="https://hozren.github.io/mouse-tim-fairy-tales/")
    parser.add_argument("--fetch-releases", action="store_true")
    args = parser.parse_args()
    build(args.root.resolve(), args.output.resolve(), args.repository, args.base_url.rstrip("/") + "/", args.fetch_releases)


if __name__ == "__main__":
    main()
