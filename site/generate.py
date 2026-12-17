#!/usr/bin/env python3
"""Generate the localized story catalog from generated/*/site.json."""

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
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

from PIL import Image


SLUG_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
LOCALE_ORDER = ("ru", "en", "sr")
ASSET_VERSION = re.sub(r"[^a-zA-Z0-9._-]", "", os.getenv("GITHUB_SHA", "local"))[:12] or "local"
LOCALES: dict[str, dict[str, Any]] = {
    "ru": {
        "html_lang": "ru", "path": "", "label": "RUS",
        "t": {
            "skip": "Перейти к содержанию", "brand": "Истории про Тима", "nav_note": "Неофициальные иллюстрированные сказки", "language_nav": "Выбор языка",
            "home_eyebrow": "Домашняя библиотека", "home_title": "Истории про мышонка Тима", "home_lead": "Новые иллюстрированные истории для совместного чтения. Каждая сказка показана один раз, а доступные языковые издания можно скачать на её странице.",
            "stories_count": "{count} сказок", "free": "Бесплатно", "catalog": "Каталог", "choose": "Выберите историю", "automatic": "Новые сказки показываются первыми и автоматически появляются здесь после сборки.",
            "filter_label": "Фильтр каталога", "filter_all": "Все", "filter_children": "Детские", "filter_adults": "Для взрослых", "empty": "В этой категории пока нет сказок.",
            "open_story": "Открыть сказку", "open_story_aria": "Открыть сказку «{title}»", "cover_alt": "Обложка: {title}",
            "language_ru": "Русский", "language_en": "English", "language_sr": "Српски", "audience_children": "Для детей", "audience_adults": "Взрослая пародия",
            "description": "Каталог новых неофициальных иллюстрированных сказок про мышонка Тима.", "footer_project": "Неофициальный творческий проект", "github": "Исходники на GitHub", "all_stories": "Все сказки", "breadcrumbs": "Хлебные крошки",
            "author": "Автор", "published": "Опубликовано", "available_editions": "Доступные издания", "edition_files": "Издание на языке: {language}", "download_epub": "Скачать EPUB", "download_pdf": "Скачать PDF", "open_files": "Открыть файлы издания", "release": "Версия и файлы в GitHub Releases",
            "read_online": "Читать на странице", "look_inside": "Веб-книга", "story_start": "Читать сказку", "preview_note": "Полный текст со всеми иллюстрациями. Можно читать прямо здесь, не скачивая книгу.",
            "reading_language": "Текст доступен на языке: {language}", "back_to_top": "Вернуться к обложке", "back_catalog": "Все сказки",
            "scene": "Сцена {number}", "scene_alt": "Иллюстрация к сцене {number} сказки «{title}»",
            "disclaimer": "Неофициальная творческая работа. Проект не связан с издателем и не является официальным продолжением серии. Права на оригинальных персонажей принадлежат правообладателям."
        },
    },
    "en": {
        "html_lang": "en", "path": "en/", "label": "ENG",
        "t": {
            "skip": "Skip to content", "brand": "Stories about Tim", "nav_note": "Unofficial illustrated stories", "language_nav": "Choose language",
            "home_eyebrow": "Family library", "home_title": "Tim the Little Mouse Stories", "home_lead": "New illustrated stories to read together. Each story appears once, with every available language edition offered on its page.",
            "stories_count": "{count} stories", "free": "Free", "catalog": "Catalog", "choose": "Choose a story", "automatic": "Newest stories appear first and are added here automatically after they are built.",
            "filter_label": "Catalog filter", "filter_all": "All", "filter_children": "Children’s", "filter_adults": "For adults", "empty": "There are no stories in this category yet.",
            "open_story": "Open story", "open_story_aria": "Open “{title}”", "cover_alt": "Cover: {title}",
            "language_ru": "Russian", "language_en": "English", "language_sr": "Serbian", "audience_children": "For children", "audience_adults": "Adult parody",
            "description": "A catalog of new unofficial illustrated stories about Tim the Little Mouse.", "footer_project": "Unofficial creative project", "github": "Source on GitHub", "all_stories": "All stories", "breadcrumbs": "Breadcrumbs",
            "author": "Author", "published": "Published", "available_editions": "Available editions", "edition_files": "{language} edition", "download_epub": "Download EPUB", "download_pdf": "Download PDF", "open_files": "Open edition files", "release": "Version and files on GitHub Releases",
            "read_online": "Read on this page", "look_inside": "Web book", "story_start": "Read the story", "preview_note": "The complete text with every illustration. Read it here without downloading the book.",
            "reading_language": "Text available in: {language}", "back_to_top": "Back to the cover", "back_catalog": "All stories",
            "scene": "Scene {number}", "scene_alt": "Illustration for scene {number} of “{title}”",
            "disclaimer": "This is an unofficial creative work. The project is not affiliated with the publisher and is not an official continuation of the series. Rights to the original characters belong to their respective owners."
        },
    },
    "sr": {
        "html_lang": "sr-Cyrl", "path": "sr/", "label": "SRB",
        "t": {
            "skip": "Пређи на садржај", "brand": "Приче о Тиму", "nav_note": "Незваничне илустроване приче", "language_nav": "Избор језика",
            "home_eyebrow": "Породична библиотека", "home_title": "Приче о мишу Тиму", "home_lead": "Нове илустроване приче за заједничко читање. Свака прича је приказана једном, а сва доступна језичка издања налазе се на њеној страници.",
            "stories_count": "{count} прича", "free": "Бесплатно", "catalog": "Каталог", "choose": "Изаберите причу", "automatic": "Најновије приче су приказане прве и аутоматски се појављују после израде.",
            "filter_label": "Филтер каталога", "filter_all": "Све", "filter_children": "За децу", "filter_adults": "За одрасле", "empty": "У овој категорији још нема прича.",
            "open_story": "Отвори причу", "open_story_aria": "Отвори причу „{title}”", "cover_alt": "Корица: {title}",
            "language_ru": "Руски", "language_en": "Енглески", "language_sr": "Српски", "audience_children": "За децу", "audience_adults": "Пародија за одрасле",
            "description": "Каталог нових незваничних илустрованих прича о мишу Тиму.", "footer_project": "Незванични креативни пројекат", "github": "Изворни код на GitHub-у", "all_stories": "Све приче", "breadcrumbs": "Путања странице",
            "author": "Аутор", "published": "Објављено", "available_editions": "Доступна издања", "edition_files": "Издање на језику: {language}", "download_epub": "Преузми EPUB", "download_pdf": "Преузми PDF", "open_files": "Отвори датотеке издања", "release": "Верзија и датотеке на GitHub Releases",
            "read_online": "Читај на страници", "look_inside": "Веб-књига", "story_start": "Читај причу", "preview_note": "Цео текст са свим илустрацијама. Причу можете читати овде без преузимања књиге.",
            "reading_language": "Текст је доступан на језику: {language}", "back_to_top": "Назад на корицу", "back_catalog": "Све приче",
            "scene": "Сцена {number}", "scene_alt": "Илустрација за сцену {number} приче „{title}”",
            "disclaimer": "Ово је незванично креативно дело. Пројекат није повезан са издавачем и није званични наставак серијала. Права на оригиналне ликове припадају њиховим носиоцима."
        },
    },
}


@dataclass(frozen=True)
class Edition:
    locale: str
    book_path: Path
    slug: str
    title: str
    language: str
    scenes: list[dict[str, Any]]
    release: dict[str, str]


@dataclass(frozen=True)
class Story:
    slug: str
    translations: dict[str, dict[str, str]]
    author_name: str
    author_url: str
    cover: Path
    audience: str
    published: str
    order: int
    editions: dict[str, Edition]

    def title(self, locale: str) -> str:
        return self.translations[locale]["title"]

    def summary(self, locale: str) -> str:
        return self.translations[locale]["summary"]

    def preview_edition(self, locale: str) -> Edition:
        return self.editions.get(locale) or self.editions.get("ru") or next(iter(self.editions.values()))


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def safe_child(root: Path, relative: str, label: str) -> Path:
    candidate = (root / relative).resolve()
    if not candidate.is_relative_to(root.resolve()) or not candidate.is_file():
        raise ValueError(f"invalid {label}: {relative}")
    return candidate


def load_releases(repository: str, token: str | None) -> list[dict[str, Any]]:
    headers = {"Accept": "application/vnd.github+json", "Cache-Control": "no-cache", "User-Agent": "mouse-tim-pages-builder"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    cache_buster = int(datetime.now(UTC).timestamp())
    request = urllib.request.Request(f"https://api.github.com/repos/{repository}/releases?per_page=100&_={cache_buster}", headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def release_links(slug: str, repository: str, releases: list[dict[str, Any]]) -> dict[str, str]:
    fallback = f"https://github.com/{repository}/releases"
    prefix = f"story-{slug}-"
    matching = [item for item in releases if item.get("tag_name", "").startswith(prefix) and not item.get("draft") and not item.get("prerelease")]
    release = max(matching, key=lambda item: item.get("published_at") or item.get("created_at") or "", default=None)
    if not release:
        return {"page": fallback}
    links = {"page": release.get("html_url", fallback)}
    for asset in release.get("assets", []):
        if asset.get("name") == f"{slug}.epub":
            links["epub"] = asset["browser_download_url"]
        elif asset.get("name") == f"{slug}.pdf":
            links["pdf"] = asset["browser_download_url"]
    return links


def normalized_locale(language: str) -> str:
    value = language.lower()
    if value.startswith("sr"):
        return "sr"
    if value.startswith("en"):
        return "en"
    if value.startswith("ru"):
        return "ru"
    return value.split("-", 1)[0]


def load_stories(root: Path, repository: str, releases: list[dict[str, Any]]) -> list[Story]:
    stories: list[Story] = []
    for site_path in sorted((root / "generated").glob("*/site.json")):
        story_dir = site_path.parent
        data = json.loads(site_path.read_text(encoding="utf-8"))
        slug = story_dir.name
        if not SLUG_RE.fullmatch(slug) or data.get("id") != slug:
            raise ValueError(f"invalid or mismatched story id: {site_path}")
        author = data.get("author") or {}
        if not author.get("name") or not author.get("url"):
            raise ValueError(f"story author name and url are required: {site_path}")
        translations = data.get("translations") or {}
        for locale in LOCALE_ORDER:
            localized = translations.get(locale) or {}
            if not localized.get("title") or not localized.get("summary"):
                raise ValueError(f"missing {locale} title or summary: {site_path}")
        cover = safe_child(story_dir, data.get("cover", ""), "site cover")
        audience = data.get("audience", "children")
        if audience not in {"children", "adults"}:
            raise ValueError(f"unsupported audience: {site_path}")
        published = data.get("published", "")
        try:
            date.fromisoformat(published)
        except (TypeError, ValueError) as error:
            raise ValueError(f"invalid published date, expected YYYY-MM-DD: {site_path}") from error
        edition_defs = data.get("editions") or {}
        if not edition_defs:
            raise ValueError(f"story has no editions: {site_path}")
        editions: dict[str, Edition] = {}
        for locale, edition_def in edition_defs.items():
            if locale not in LOCALE_ORDER or not isinstance(edition_def, dict):
                raise ValueError(f"unsupported edition locale {locale}: {site_path}")
            book_path = safe_child(story_dir, edition_def.get("book", ""), "edition manifest")
            book = json.loads(book_path.read_text(encoding="utf-8"))
            edition_slug = book.get("slug", "")
            if not SLUG_RE.fullmatch(edition_slug):
                raise ValueError(f"invalid edition slug: {book_path}")
            if normalized_locale(book.get("language", "")) != locale:
                raise ValueError(f"edition locale does not match book language: {book_path}")
            if book.get("creator") != author["name"]:
                raise ValueError(f"book creator must match site author: {book_path}")
            scenes = book.get("scenes") or []
            if not scenes:
                raise ValueError(f"edition has no scenes: {book_path}")
            editions[locale] = Edition(locale, book_path, edition_slug, book["title"], book["language"], scenes, release_links(edition_slug, repository, releases))
        stories.append(Story(slug, translations, author["name"], author["url"], cover, audience, published, int(data.get("order", 1000)), editions))
    return sorted(stories, key=lambda item: (-date.fromisoformat(item.published).toordinal(), -item.order, item.title("ru").casefold()))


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
  <link rel="stylesheet" href="{asset_prefix}styles.css?v={ASSET_VERSION}">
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
<header class="site-header"><div class="nav shell">
  <a class="brand" href="{home}"><span class="brand-mark" aria-hidden="true">Т</span><span class="brand-text">{t['brand']}</span></a>
  <div class="nav-tools"><span class="nav-note">{t['nav_note']}</span>{language_switch(locale, base_url, slug)}</div>
</div></header>"""


def footer(home: str, repository: str, locale: str) -> str:
    t = LOCALES[locale]["t"]
    return f"""<footer class="site-footer"><div class="footer-inner shell">
  <p>{t['footer_project']} · {datetime.now(UTC).year}</p>
  <p><a href="https://github.com/{esc(repository)}">{t['github']}</a> · <a href="{home}">{t['all_stories']}</a></p>
</div></footer>"""


def language_label(locale: str, interface_locale: str) -> str:
    return LOCALES[interface_locale]["t"][f"language_{locale}"]


def published_date(value: str, locale: str) -> str:
    published = date.fromisoformat(value)
    if locale == "en":
        months = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
        return f"{months[published.month - 1]} {published.day}, {published.year}"
    suffix = "." if locale == "sr" else ""
    return f"{published.day:02d}.{published.month:02d}.{published.year}{suffix}"


def story_labels(story: Story, locale: str) -> tuple[str, str]:
    t = LOCALES[locale]["t"]
    audience_label = t["audience_adults"] if story.audience == "adults" else t["audience_children"]
    edition_labels = " · ".join(language_label(key, locale) for key in story.editions)
    return audience_label, edition_labels


def index_page(stories: list[Story], base_url: str, repository: str, locale: str) -> str:
    t = LOCALES[locale]["t"]
    asset_prefix = "assets/" if locale == "ru" else "../assets/"
    cards = []
    for story in stories:
        title = story.title(locale)
        audience_label, edition_labels = story_labels(story, locale)
        cards.append(f"""<article class="story-card" data-story-card data-story-id="{story.slug}" data-audience="{story.audience}">
  <a class="story-cover" href="stories/{story.slug}/" tabindex="-1" aria-hidden="true"><img src="{asset_prefix}covers/{story.slug}-560.webp" srcset="{asset_prefix}covers/{story.slug}-560.webp 560w, {asset_prefix}covers/{story.slug}-900.webp 900w" sizes="(max-width: 650px) 100vw, (max-width: 900px) 50vw, 33vw" width="560" height="840" alt="{esc(t['cover_alt'].format(title=title))}" loading="lazy"></a>
  <div class="story-body">
    <div class="story-tags"><span class="tag">{audience_label}</span><span class="tag">{esc(edition_labels)}</span></div>
    <p class="published-date">{t['published']}: <time datetime="{story.published}">{published_date(story.published, locale)}</time></p><h3>{esc(title)}</h3><p class="byline">{t['author']}: <a href="{esc(story.author_url)}">{esc(story.author_name)}</a></p><p>{esc(story.summary(locale))}</p>
    <a class="card-link" href="stories/{story.slug}/" aria-label="{esc(t['open_story_aria'].format(title=title))}">{t['open_story']}</a>
  </div>
</article>""")
    canonical = locale_url(base_url, locale)
    return f"""{head(t['home_title'], t['description'], asset_prefix, canonical, locale, alternates(base_url))}
<body>
{header('./', locale, base_url)}
<main id="main">
  <section class="hero"><div class="hero-inner shell">
    <p class="eyebrow">{t['home_eyebrow']}</p><h1>{t['home_title']}</h1><p class="hero-lead">{t['home_lead']}</p>
    <div class="hero-meta"><span class="pill">{t['stories_count'].format(count=len(stories))}</span><span class="pill">EPUB · PDF</span><span class="pill">{t['free']}</span></div>
  </div></section>
  <section class="catalog shell" aria-labelledby="catalog-title">
    <div class="section-head"><div><p class="eyebrow">{t['catalog']}</p><h2 id="catalog-title">{t['choose']}</h2><p>{t['automatic']}</p></div>
      <div class="filters" aria-label="{t['filter_label']}">
        <button class="filter" type="button" data-filter="all" aria-pressed="true">{t['filter_all']}</button>
        <button class="filter" type="button" data-filter="children" aria-pressed="false">{t['filter_children']}</button>
        <button class="filter" type="button" data-filter="adults" aria-pressed="false">{t['filter_adults']}</button>
      </div></div>
    <div class="story-grid">{''.join(cards)}</div><p class="empty" data-empty hidden>{t['empty']}</p>
  </section>
</main>
{footer('./', repository, locale)}
<script src="{asset_prefix}app.js?v={ASSET_VERSION}" defer></script>
</body></html>
"""


def download_editions(story: Story, locale: str) -> str:
    t = LOCALES[locale]["t"]
    groups = []
    for key, edition in story.editions.items():
        label = language_label(key, locale)
        buttons = []
        if edition.release.get("epub"):
            buttons.append(f'<a class="button primary" href="{esc(edition.release["epub"])}">{t["download_epub"]}</a>')
        if edition.release.get("pdf"):
            buttons.append(f'<a class="button" href="{esc(edition.release["pdf"])}">{t["download_pdf"]}</a>')
        if not buttons:
            buttons.append(f'<a class="button primary" href="{esc(edition.release["page"])}">{t["open_files"]}</a>')
        groups.append(f"""<section class="edition-row" data-edition="{key}"><div class="edition-heading"><strong>{esc(t['edition_files'].format(language=label))}</strong><span>{esc(edition.title)}</span></div><div class="actions">{''.join(buttons)}</div><a class="release-link" href="{esc(edition.release['page'])}">{t['release']}</a></section>""")
    return f'<div class="edition-downloads"><h2>{t["available_editions"]}</h2>{"".join(groups)}</div>'


def story_page(story: Story, base_url: str, repository: str, locale: str) -> str:
    t = LOCALES[locale]["t"]
    title = story.title(locale)
    summary = story.summary(locale)
    edition = story.preview_edition(locale)
    asset_prefix = "../../../assets/" if locale != "ru" else "../../assets/"
    home = "../../"
    story_url = locale_url(base_url, locale, story.slug)
    cover_url = f"{base_url}assets/covers/{story.slug}-900.webp"
    audience_label, edition_labels = story_labels(story, locale)
    scenes = []
    for index, scene in enumerate(edition.scenes, start=1):
        paragraphs = "".join(f"<p>{esc(text)}</p>" for text in scene.get("paragraphs", []))
        scene_alt = scene.get("alt") or t["scene_alt"].format(number=index, title=title)
        scenes.append(f"""<article class="scene" data-scene="{index}">
  <img src="{asset_prefix}scenes/{story.slug}-{index:02d}-760.webp" srcset="{asset_prefix}scenes/{story.slug}-{index:02d}-760.webp 760w, {asset_prefix}scenes/{story.slug}-{index:02d}-1200.webp 1200w" sizes="(max-width: 650px) calc(100vw - 3.2rem), (max-width: 1100px) 46vw, 540px" width="1200" height="800" alt="{esc(scene_alt)}" loading="lazy" decoding="async">
  <div><p class="scene-label">{t['scene'].format(number=f'{index:02d}')}</p><div class="scene-copy" lang="{esc(edition.language)}">{paragraphs}</div></div>
</article>""")
    json_ld = json.dumps({"@context": "https://schema.org", "@type": "Book", "name": title, "author": {"@type": "Person", "name": story.author_name, "url": story.author_url}, "datePublished": story.published, "description": summary, "image": cover_url, "url": story_url, "isFamilyFriendly": story.audience == "children", "workExample": [{"@type": "Book", "name": item.title, "inLanguage": item.language} for item in story.editions.values()]}, ensure_ascii=False).replace("</", "<\\/")
    return f"""{head(title, summary, asset_prefix, story_url, locale, alternates(base_url, story.slug), cover_url)}
<body>
{header(home, locale, base_url, story.slug)}
<main id="main" class="detail-main shell">
  <nav class="breadcrumbs" aria-label="{t['breadcrumbs']}"><a href="{home}">{t['all_stories']}</a> <span aria-hidden="true">/</span> {esc(title)}</nav>
  <section class="book-hero">
    <picture class="detail-cover"><img src="{asset_prefix}covers/{story.slug}-900.webp" width="900" height="1350" alt="{esc(t['cover_alt'].format(title=title))}"></picture>
    <div class="detail-copy"><p class="eyebrow">{audience_label}</p><h1>{esc(title)}</h1>
      <p class="byline detail-byline">{t['author']}: <a href="{esc(story.author_url)}">{esc(story.author_name)}</a></p><p class="published-date detail-published">{t['published']}: <time datetime="{story.published}">{published_date(story.published, locale)}</time></p><p class="detail-summary">{esc(summary)}</p><div class="detail-meta"><span class="pill">{esc(edition_labels)}</span><span class="pill">EPUB · PDF · HTML</span></div>
      <p><a class="button primary read-online" href="#read-story">{t['read_online']}</a></p>
      {download_editions(story, locale)}
    </div>
  </section>
  <section id="read-story" class="reader-section" aria-labelledby="reader-title" data-scene-count="{len(edition.scenes)}" data-paragraph-count="{sum(len(scene.get('paragraphs', [])) for scene in edition.scenes)}"><div class="reader-intro"><p class="eyebrow">{t['look_inside']}</p><h2 id="reader-title">{t['story_start']}</h2><p>{t['preview_note']}</p><p class="reading-language">{esc(t['reading_language'].format(language=language_label(edition.locale, locale)))}</p></div><div class="scene-list">{''.join(scenes)}</div><nav class="reader-end" aria-label="{esc(t['story_start'])}"><a class="button" href="#main">{t['back_to_top']}</a><a class="button" href="{home}">{t['back_catalog']}</a></nav></section>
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
        edition = story.preview_edition("ru")
        for index, scene in enumerate(edition.scenes, start=1):
            source = safe_child(edition.book_path.parent, scene["image"], "scene image")
            save_webp(source, output / "assets" / "scenes" / f"{story.slug}-{index:02d}-760.webp", 760, 80)
            save_webp(source, output / "assets" / "scenes" / f"{story.slug}-{index:02d}-1200.webp", 1200, 82)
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
    print(f"Generated {len(stories)} stories and {sum(len(item.editions) for item in stories)} editions in {len(LOCALE_ORDER)} locales ({len(urls)} pages) in {output}")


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
