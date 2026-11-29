# book.json assembly schema

Create this file only after the story and scene plan are final. It is an explicit bridge between the editorial text and the deterministic EPUB builder.

```json
{
  "title": "Book title",
  "creator": "Андрей Тумаков",
  "language": "ru",
  "identifier": "urn:uuid:replace-with-a-real-uuid",
  "slug": "lowercase-story-slug",
  "source_root": "../..",
  "cover": "images/cover.png",
  "stylesheet": "epub.css",
  "rendering": {
    "max_image_dimension": 1100,
    "jpeg_quality": 76
  },
  "scenes": [
    {
      "image": "images/scene-01.png",
      "alt": "Concise factual description of the image",
      "paragraphs": [
        "First paragraph of this scene.",
        "Second paragraph or dialogue."
      ]
    }
  ]
}
```

Required top-level fields are `title`, `creator`, `language`, `identifier`, `slug`, `cover`, and a non-empty `scenes` array. The optional `source_root` changes the base directory for `cover`, `stylesheet`, and scene images. Use `../..` in `editions/<locale>/book.json` to reuse the canonical story's master images without binary copies. It must resolve inside the canonical directory containing `site.json`; escaping that directory is rejected. Omit it for an edition with its own local assets. The optional `stylesheet` points to a CSS file under the effective source root; when omitted, the builder uses its own readable default.

`creator` is the published book author and must be `Андрей Тумаков` for this project. It is written into EPUB metadata and content and into PDF metadata and the title page. Do not replace it with the agent name, tool name, or production credit.

Each scene requires `image`, `alt`, and a non-empty `paragraphs` array. Paths are relative to the effective source root and must remain inside the canonical story directory. Images must be PNG, JPEG, GIF, or SVG. Use continuous filenames `scene-01` through `scene-N`; the builder checks this order.

The optional `rendering` object controls publication derivatives while leaving master images untouched. `max_image_dimension` accepts 800–4000 pixels and `jpeg_quality` accepts 60–95. Defaults are 1100 and 76, which are intended for compact screen-reading editions. Raise them explicitly only when a print-oriented export is required. PNG and JPEG masters are converted to optimized progressive JPEG inside EPUB and PDF; SVG and GIF assets are copied into EPUB without conversion.

Generate a UUID locally, for example:

```bash
python3 -c 'import uuid; print("urn:uuid:" + str(uuid.uuid4()))'
```

Do not put planning notes, prompts, or hidden instructions in `book.json`; only final book metadata and published scene text belong there.
