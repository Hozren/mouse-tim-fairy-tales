---
name: tim-story-production
description: Create, substantively revise, or rebuild an unofficial illustrated children's story in the local «Мышонок Тим» project, with corpus-based literary design, paragraph-by-paragraph natural-language editing, consistent illustrations, and validated EPUB3/PDF editions. Not for corpus analysis alone or editing original books in origin/.
---

# Tim Story Production

Produce one complete story under `generated/<story-id>/` from the repository root. One directory represents one narrative work, not one language edition. Treat `origin/` as read-only and never present the result as an official continuation or as a work by the original author.

Before writing:

1. Read `AGENTS.md`, `docs/artifact-registry.md`, and the relevant parts of `docs/literary-analysis.md`.
2. Choose one canon explicitly. For the Topo Tip canon use Tim, Lily, Teddy, family and the preschool world; never merge it with Diana Bulusheva's separate green-forest canon.
3. Preserve the user's premise and its concrete required beats. Ask only when a missing choice would materially change the story.
4. Read [references/production-workflow.md](references/production-workflow.md) and follow its literary, visual, artifact, and quality gates.
5. For new prose or a substantive revision, read [references/natural-language-review.md](references/natural-language-review.md). Compare primary texts, assess every paragraph on the subjective 1–10 naturalness scale, revise weak passages, and preserve the before/after editorial report in `docs/`.

Create the full draft and provisional scene plan, complete the natural-language review, then finalize scenes before generating images. Do not substitute a successful build or a high average score for a coherent whole-story reread. Build a visual character anchor first, then use it as a reference for the cover and every scene. Generate original compositions with the corpus's broad visual qualities; do not copy a published illustration or request imitation of a named illustrator.

Keep shared master images in `images/`. Create `book.json` only after text and scene numbering are final; its schema is in [references/book-json-schema.md](references/book-json-schema.md). Create the required website manifest described in [references/site-json-schema.md](references/site-json-schema.md), including the first publication date and localized title and summary for every supported website locale. The first checked edition may remain at the story root. Add later translations below `editions/<locale>/`, set `source_root` to `../..` when they reuse the canonical story images, and register them in the same `site.json`; never create a second top-level story directory or copy the master illustrations for a translation.

Install `.github/requirements-build.txt`, then build the EPUB with:

```bash
python3 .skills/tim-story-production/scripts/build_epub.py \
  generated/<story-slug>
```

Build the PDF from the same manifest:

```bash
python3 .skills/tim-story-production/scripts/build_pdf.py \
  generated/<story-slug>
```

Both builders default to the repository’s ignored `_dist/<edition-slug>/`. Publish each language edition as its own EPUB/PDF pair through GitHub Releases; do not commit publication binaries or ZIP duplicates. Preserve unpacked books in `origin/` for analysis; original EPUB archives are intentionally omitted.

The builders validate required metadata, scene/image alignment, internal references, ZIP integrity, the EPUB `mimetype` entry, the PDF header, and the PDF page count. Do not report completion until all literary, visual, artifact, EPUB, and PDF checks pass.

At the end, update `docs/artifact-registry.md` and the current state plus change log in `AGENTS.md`, as required by the project rules.
