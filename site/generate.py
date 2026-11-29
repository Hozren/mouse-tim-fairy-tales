#!/usr/bin/env python3
"""Generate the localized static GitHub Pages catalog from generated/*/book.json."""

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
LOCALE_ORDER = ("ru", "en", "sr")
LOCALES: dict[str, dict[str, Any]] = {
    "ru": {
        "html_lang": "ru", "path": "", "label": "RUS",
        "t": {
            "skip": "Перейти к содержанию", "brand": "Истории про Тима", "nav_note": "Неофициальные иллюстрированные сказки", "language_nav": "Выбор языка",
            "home_eyebrow": "Домашняя библиотека", "home_title": "Истории про мышонка Тима", "home_lead": "Новые иллюстрированные истории для совместного чтения. Выберите обложку, загляните внутрь и скачайте готовую книгу в EPUB или PDF.",
            "books_count": "{count} книг", "free": "Бесплатно", "catalog": "Каталог", "choose": "Выберите историю", "automatic": "Каждая новая сборка автоматически появляется здесь.",
            "filter_label": "Фильтр каталога", "filter_all": "Все", "filter_children": "Детские", "filter_adults": "Для взрослых", "filter_serbian": "На српском", "empty": "В этой категории пока нет сказок.",
            "open_story": "Открыть сказку", "open_story_aria": "Открыть сказку «{title}»", "cover_alt": "Обложка: {title}", "language_ru": "Русский", "language_sr": "Српски",
            "audience_children": "Для детей", "audience_adults": "Взрослая пародия", "scenes": "{count} сцен", "description": "Каталог новых неофициальных иллюстрированных сказок про мышонка Тима.",
            "footer_project": "Неофициальный творческий проект", "github": "Исходники на GitHub", "all_stories": "Все сказки", "breadcrumbs": "Хлебные крошки",
            "download_epub": "Скачать EPUB", "download_pdf": "Скачать PDF", "open_files": "Открыть файлы книги", "release": "Версия и файлы на GitHub Releases",
            "look_inside": "Заглянуть внутрь", "story_start": "Начало истории", "preview_note": "Первые три сцены книги. Полная версия с иллюстрациями доступна в EPUB и PDF.",
            "scene": "Сцена {number}", "scene_alt": "Иллюстрация к сцене {number} книги «{title}»",
            "disclaimer": "Неофициальная творческая работа. Проект не связан с издателем и не является официальным продолжением серии. Права на оригинальных персонажей принадлежат правообладателям."
        },
    },
    "en": {
        "html_lang": "en", "path": "en/", "label": "ENG",
        "t": {
            "skip": "Skip to content", "brand": "Stories about Tim", "nav_note": "Unofficial illustrated stories", "language_nav": "Choose language",
            "home_eyebrow": "Family library", "home_title": "Tim the Little Mouse Stories", "home_lead": "New illustrated stories to read together. Pick a cover, look inside, and download the finished book as EPUB or PDF.",
            "books_count": "{count} books", "free": "Free", "catalog": "Catalog", "choose": "Choose a story", "automatic": "Every new build appears here automatically.",
            "filter_label": "Catalog filter", "filter_all": "All", "filter_children": "Children’s", "filter_adults": "For adults", "filter_serbian": "In Serbian", "empty": "There are no stories in this category yet.",
            "open_story": "Open story", "open_story_aria": "Open “{title}”", "cover_alt": "Cover: {title}", "language_ru": "Russian", "language_sr": "Serbian",
            "audience_children": "For children", "audience_adults": "Adult parody", "scenes": "{count} scenes", "description": "A catalog of new unofficial illustrated stories about Tim the Little Mouse.",
            "footer_project": "Unofficial creative project", "github": "Source on GitHub", "all_stories": "All stories", "breadcrumbs": "Breadcrumbs",
            "download_epub": "Download EPUB", "download_pdf": "Download PDF", "open_files": "Open book files", "release": "Version and files on GitHub Releases",
            "look_inside": "Look inside", "story_start": "The story begins", "preview_note": "The first three scenes. The complete illustrated book is available as EPUB and PDF.",
            "scene": "Scene {number}", "scene_alt": "Illustration for scene {number} of “{title}”",
            "disclaimer": "This is an unofficial creative work. The project is not affiliated with the publisher and is not an official continuation of the series. Rights to the original characters belong to their respective owners."
        },
    },
    "sr": {
        "html_lang": "sr-Cyrl", "path": "sr/", "label": "SRB",
        "t": {
            "skip": "Пређи на садржај", "brand": "Приче о Тиму", "nav_note": "Незваничне илустроване приче", "language_nav": "Избор језика",
            "home_eyebrow": "Породична библиотека", "home_title": "Приче о мишу Тиму", "home_lead": "Нове илустроване приче за заједничко читање. Изаберите корицу, завирите у књигу и преузмите готово издање у EPUB или PDF формату.",
            "books_count": "{count} књига", "free": "Бесплатно", "catalog": "Каталог", "choose": "Изаберите причу", "automatic": "Свако ново издање се аутоматски појављује овде.",
            "filter_label": "Филтер каталога", "filter_all": "Све", "filter_children": "За децу", "filter_adults": "За одрасле", "filter_serbian": "На српском", "empty": "У овој категорији још нема прича.",
            "open_story": "Отвори причу", "open_story_aria": "Отвори причу „{title}”", "cover_alt": "Корица: {title}", "language_ru": "Руски", "language_sr": "Српски",
            "audience_children": "За децу", "audience_adults": "Пародија за одрасле", "scenes": "{count} сцена", "description": "Каталог нових незваничних илустрованих прича о мишу Тиму.",
            "footer_project": "Незванични креативни пројекат", "github": "Изворни код на GitHub-у", "all_stories": "Све приче", "breadcrumbs": "Путања странице",
            "download_epub": "Преузми EPUB", "download_pdf": "Преузми PDF", "open_files": "Отвори датотеке књиге", "release": "Верзија и датотеке на GitHub Releases",
            "look_inside": "Завирите у књигу", "story_start": "Почетак приче", "preview_note": "Прве три сцене књиге. Цело илустровано издање доступно је у EPUB и PDF формату.",
            "scene": "Сцена {number}", "scene_alt": "Илустрација за сцену {number} књиге „{title}”",
            "disclaimer": "Ово је незванично креативно дело. Пројекат није повезан са издавачем и није званични наставак серијала. Права на оригиналне ликове припадају њиховим носиоцима."
        },
    },
}


@dataclass(frozen=True)
class Story:
    slug: str
    title: str
    language: str
    audience: str
    summaries: dict[str, str]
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
    request = urllib.request.Request(f"https://api.github.com/repos/{repository}/releases?per_page=100", headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def release_links(slug: str, repository: str, releases: list[dict[str, Any]]) -> dict[str, str]:
    fallback = f"https://github.com/{repository}/releases"
    prefix = f"story-{slug}-"
    release = next((item for item in releases if item.get("tag_name", "").startswith(prefix) and not item.get("draft") and not item.get("prerelease")), None)
    if not release:
        return {"page": fallback}
    links = {"page": release.get("html_url", fallback)}
    for asset in release.get("assets", []):
        if asset.get("name") == f"{slug}.epub":
            links["epub"] = asset["browser_download_url"]
        elif asset.get("name") == f"{slug}.pdf":
            links["pdf"] = asset["browser_download_url"]
    return links


def load_translations(root: Path) -> dict[str, dict[str, str]]:
    data = json.loads((root / "site" / "translations.json").read_text(encoding="utf-8"))
    for slug, summaries in data.items():
        if not SLUG_RE.fullmatch(slug) or not all(locale in summaries for locale in LOCALE_ORDER):
            raise ValueError(f"invalid story translations: {slug}")
    return data


def load_stories(root: Path, repository: str, releases: list[dict[str, Any]]) -> list[Story]:
    translations = load_translations(root)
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
        language = "sr" if data.get("language", "ru").lower().startswith("sr") else "ru"
        audience = site.get("audience", "children")
        if audience not in {"children", "adults"}:
            raise ValueError(f"unsupported audience in {book_path}: {audience}")
        fallback = site.get("summary", "Иллюстрированная история о мышонке Тиме и его семье.")
        summaries = {locale: translations.get(slug, {}).get(locale, fallback) for locale in LOCALE_ORDER}
        stories.append(Story(slug, data["title"], language, audience, summaries, cover, scenes, int(site.get("order", 1000)), release_links(slug, repository, releases)))
    unknown = set(translations) - {story.slug for story in stories}
    if unknown:
        raise ValueError(f"translations reference missing stories: {', '.join(sorted(unknown))}")
    return sorted(stories, key=lambda item: (item.order, item.title.casefold()))


def save_webp(source: Path, destination: Path, width: int, quality: int = 82) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(source) as image:
        image.thumbnail((width, width * 2), Image.Resampling.LANCZOS)
        if image.mode not in ("RGB", "RGBA"):
            image = image.convert("RGB")
        image.save(destination, "WEBP", quality=quality, method=6)


def locale_url(base_url: str, locale: str, slug: str | None = None) -> str:
    url = f"{base_url}{LOCALES[locale]['path']}"
    return f"{url}stories/{slug}/" if slug else url


def alternates(base_url: str, slug: str | None = None) -> dict[str, str]:
    return {locale: locale_url(base_url, locale, slug) for locale in LOCALE_ORDER}


def head(title: str, description: str, asset_prefix: str, canonical: str, locale: str, alternate_urls: dict[str, str], image_url: str | None = None) -> str:
    image_meta = f'<meta property="og:image" content="{esc(image_url)}">' if image_url else ""
    alternate_links = "\n  ".join(f'<link rel="alternate" hreflang="{esc(LOCALES[key]["html_lang"])}" href="{esc(url)}">' for key, url in alternate_urls.items())
    return f"""<!doctype html>
<html lang="{esc(LOCALES[locale]['html_lang'])}">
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
  {alternate_links}
  <link rel="alternate" hreflang="x-default" href="{esc(alternate_urls['ru'])}">
  <link rel="icon" href="{asset_prefix}favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="{asset_prefix}styles.css">
  <title>{esc(title)}</title>
</head>"""


def language_switch(locale: str, base_url: str, slug: str | None = None) -> str:
    links = []
    for key in LOCALE_ORDER:
        current = ' aria-current="page"' if key == locale else ""
        links.append(f'<a class="lang-link" href="{esc(locale_url(base_url, key, slug))}" hreflang="{esc(LOCALES[key]["html_lang"])}"{current}>{LOCALES[key]["label"]}</a>')
    return f'<nav class="language-switch" aria-label="{esc(LOCALES[locale]["t"]["language_nav"])}">{"".join(links)}</nav>'


def header(home: str, locale: str, base_url: str, slug: str | None = None) -> str:
    t = LOCALES[locale]["t"]
    return f"""<a class="skip-link" href="#main">{t['skip']}</a>
<header class="site-header">
  <div class="nav shell">
    <a class="brand" href="{home}"><span class="brand-mark" aria-hidden="true">Т</span><span class="brand-text">{t['brand']}</span></a>
    <div class="nav-tools"><span class="nav-note">{t['nav_note']}</span>{language_switch(locale, base_url, slug)}</div>
  </div>
</header>"""


def footer(home: str, repository: str, locale: str) -> str:
    t = LOCALES[locale]["t"]
    return f"""<footer class="site-footer"><div class="footer-inner shell">
  <p>{t['footer_project']} · {datetime.now(UTC).year}</p>
  <p><a href="https://github.com/{esc(repository)}">{t['github']}</a> · <a href="{home}">{t['all_stories']}</a></p>
</div></footer>"""


def story_labels(story: Story, locale: str) -> tuple[str, str, str]:
    t = LOCALES[locale]["t"]
    language_label = t["language_sr"] if story.language == "sr" else t["language_ru"]
    audience_label = t["audience_adults"] if story.audience == "adults" else t["audience_children"]
    return language_label, audience_label, t["scenes"].format(count=len(story.scenes))


def index_page(stories: list[Story], base_url: str, repository: str, locale: str) -> str:
    t = LOCALES[locale]["t"]
    asset_prefix = "assets/" if locale == "ru" else "../assets/"
    cards = []
    for story in stories:
        language_label, audience_label, scene_label = story_labels(story, locale)
        cards.append(f"""<article class="story-card" data-story-card data-language="{story.language}" data-audience="{story.audience}">
  <a class="story-cover" href="stories/{story.slug}/" tabindex="-1" aria-hidden="true"><img src="{asset_prefix}covers/{story.slug}-560.webp" srcset="{asset_prefix}covers/{story.slug}-560.webp 560w, {asset_prefix}covers/{story.slug}-900.webp 900w" sizes="(max-width: 650px) 100vw, (max-width: 900px) 50vw, 33vw" width="560" height="840" alt="{esc(t['cover_alt'].format(title=story.title))}" loading="lazy"></a>
  <div class="story-body">
    <div class="story-tags"><span class="tag">{language_label}</span><span class="tag">{audience_label}</span><span class="tag">{scene_label}</span></div>
    <h3>{esc(story.title)}</h3><p>{esc(story.summaries[locale])}</p>
    <a class="card-link" href="stories/{story.slug}/" aria-label="{esc(t['open_story_aria'].format(title=story.title))}">{t['open_story']}</a>
  </div>
</article>""")
    canonical = locale_url(base_url, locale)
    return f"""{head(t['home_title'], t['description'], asset_prefix, canonical, locale, alternates(base_url))}
<body>
{header('./', locale, base_url)}
<main id="main">
  <section class="hero"><div class="hero-inner shell">
    <p class="eyebrow">{t['home_eyebrow']}</p><h1>{t['home_title']}</h1><p class="hero-lead">{t['home_lead']}</p>
    <div class="hero-meta"><span class="pill">{t['books_count'].format(count=len(stories))}</span><span class="pill">EPUB · PDF</span><span class="pill">{t['free']}</span></div>
  </div></section>
  <section class="catalog shell" aria-labelledby="catalog-title">
    <div class="section-head"><div><p class="eyebrow">{t['catalog']}</p><h2 id="catalog-title">{t['choose']}</h2><p>{t['automatic']}</p></div>
      <div class="filters" aria-label="{t['filter_label']}">
        <button class="filter" type="button" data-filter="all" aria-pressed="true">{t['filter_all']}</button>
        <button class="filter" type="button" data-filter="children" aria-pressed="false">{t['filter_children']}</button>
        <button class="filter" type="button" data-filter="adults" aria-pressed="false">{t['filter_adults']}</button>
        <button class="filter" type="button" data-filter="sr" aria-pressed="false">{t['filter_serbian']}</button>
      </div></div>
    <div class="story-grid">{''.join(cards)}</div><p class="empty" data-empty hidden>{t['empty']}</p>
  </section>
</main>
{footer('./', repository, locale)}
<script src="{asset_prefix}app.js" defer></script>
</body></html>
"""


def download_buttons(story: Story, locale: str) -> str:
    t = LOCALES[locale]["t"]
    buttons = []
    if story.release.get("epub"):
        buttons.append(f'<a class="button primary" href="{esc(story.release["epub"])}">{t["download_epub"]}</a>')
    if story.release.get("pdf"):
        buttons.append(f'<a class="button" href="{esc(story.release["pdf"])}">{t["download_pdf"]}</a>')
    if not buttons:
        buttons.append(f'<a class="button primary" href="{esc(story.release["page"])}">{t["open_files"]}</a>')
    return "".join(buttons)


def story_page(story: Story, base_url: str, repository: str, locale: str) -> str:
    t = LOCALES[locale]["t"]
    asset_prefix = "../../../assets/" if locale != "ru" else "../../assets/"
    home = "../../"
    story_url = locale_url(base_url, locale, story.slug)
    cover_url = f"{base_url}assets/covers/{story.slug}-900.webp"
    language_label, audience_label, scene_label = story_labels(story, locale)
    previews = []
    for index, scene in enumerate(story.scenes[:3], start=1):
        paragraphs = "".join(f"<p>{esc(text)}</p>" for text in scene.get("paragraphs", [])[:3])
        previews.append(f"""<article class="scene">
  <img src="{asset_prefix}previews/{story.slug}-{index:02d}.webp" width="760" height="507" alt="{esc(t['scene_alt'].format(number=index, title=story.title))}" loading="lazy">
  <div><p class="scene-label">{t['scene'].format(number=f'{index:02d}')}</p><div class="scene-copy" lang="{'sr-Cyrl' if story.language == 'sr' else 'ru'}">{paragraphs}</div></div>
</article>""")
    json_ld = json.dumps({"@context": "https://schema.org", "@type": "Book", "name": story.title, "inLanguage": "sr-Cyrl" if story.language == "sr" else "ru", "description": story.summaries[locale], "image": cover_url, "url": story_url, "isFamilyFriendly": story.audience == "children"}, ensure_ascii=False).replace("</", "<\\/")
    return f"""{head(story.title, story.summaries[locale], asset_prefix, story_url, locale, alternates(base_url, story.slug), cover_url)}
<body>
{header(home, locale, base_url, story.slug)}
<main id="main" class="detail-main shell">
  <nav class="breadcrumbs" aria-label="{t['breadcrumbs']}"><a href="{home}">{t['all_stories']}</a> <span aria-hidden="true">/</span> {esc(story.title)}</nav>
  <section class="book-hero">
    <picture class="detail-cover"><img src="{asset_prefix}covers/{story.slug}-900.webp" width="900" height="1350" alt="{esc(t['cover_alt'].format(title=story.title))}"></picture>
    <div class="detail-copy"><p class="eyebrow">{audience_label}</p><h1 lang="{'sr-Cyrl' if story.language == 'sr' else 'ru'}">{esc(story.title)}</h1>
      <p class="detail-summary">{esc(story.summaries[locale])}</p><div class="detail-meta"><span class="pill">{language_label}</span><span class="pill">{scene_label}</span><span class="pill">EPUB · PDF</span></div>
      <div class="actions">{download_buttons(story, locale)}</div><p class="release-note"><a href="{esc(story.release['page'])}">{t['release']}</a></p>
    </div>
  </section>
  <section class="preview-section" aria-labelledby="preview-title"><div class="preview-intro"><p class="eyebrow">{t['look_inside']}</p><h2 id="preview-title">{t['story_start']}</h2><p>{t['preview_note']}</p></div><div class="scene-list">{''.join(previews)}</div></section>
  <aside class="disclaimer">{t['disclaimer']}</aside>
</main>
{footer(home, repository, locale)}
<script type="application/ld+json">{json_ld}</script>
</body></html>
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
    urls: list[str] = []
    for locale in LOCALE_ORDER:
        locale_dir = output / LOCALES[locale]["path"]
        locale_dir.mkdir(parents=True, exist_ok=True)
        (locale_dir / "index.html").write_text(index_page(stories, base_url, repository, locale), encoding="utf-8")
        urls.append(locale_url(base_url, locale))
        for story in stories:
            detail_dir = locale_dir / "stories" / story.slug
            detail_dir.mkdir(parents=True, exist_ok=True)
            (detail_dir / "index.html").write_text(story_page(story, base_url, repository, locale), encoding="utf-8")
            urls.append(locale_url(base_url, locale, story.slug))
    (output / ".nojekyll").touch()
    (output / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {base_url}sitemap.xml\n", encoding="utf-8")
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{esc(url)}</loc></url>" for url in urls) + "</urlset>\n"
    (output / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    print(f"Generated {len(stories)} stories in {len(LOCALE_ORDER)} locales ({len(urls)} pages) in {output}")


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
