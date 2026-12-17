# site.json schema

Every top-level story directory must contain `site.json`. One manifest represents one narrative work and groups all of its language editions into one website card and one canonical story page.

```json
{
  "id": "canonical-story-id",
  "author": {
    "name": "Андрей Тумаков",
    "url": "https://github.com/Hozren"
  },
  "cover": "images/cover.png",
  "audience": "children",
  "published": "2026-12-17",
  "order": 100,
  "translations": {
    "ru": { "title": "Название", "summary": "Описание" },
    "en": { "title": "Title", "summary": "Description" },
    "sr": { "title": "Наслов", "summary": "Опис" }
  },
  "editions": {
    "ru": { "book": "book.json" },
    "en": { "book": "editions/en/book.json" },
    "sr": { "book": "editions/sr/book.json" }
  }
}
```

Rules:

1. `id` must equal the top-level directory name and is the stable website URL key.
2. `cover` is the shared card image for the story and must remain inside its directory.
3. `translations` must contain a localized `title` and `summary` for every website locale: `ru`, `en`, and `sr`. These fields localize the catalog, not the book text.
4. `editions` lists only book translations that actually exist and have passed editorial review. A new story may start with one edition. Add another key only when its `book.json`, text, and assets are ready.
5. Each edition has its own `book.json`, language code, slug, EPUB/PDF build, and GitHub Release. A translated edition is not a second story and must not receive another top-level `generated/` directory.
6. `author.name` must match `creator` in every listed `book.json`.
7. `audience` is `children` or `adults`. `published` is the first publication date in ISO `YYYY-MM-DD` format; the catalog sorts by this field with newest stories first. `order` is only the descending tie-breaker for stories published on the same date.
8. Translations may reuse the canonical `images/` by setting `source_root` to `../..` in their `book.json`; do not duplicate identical master images into every language directory.
