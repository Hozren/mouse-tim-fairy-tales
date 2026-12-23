# Natural-language editorial review

Required for a new story or a substantive prose revision, before commissioning images or freezing publication text. For a mechanical correction, check the affected passage and its neighbors without manufacturing a full audit. This requirement does not authorize rewriting other existing books.

## What “human” means here

Optimize for how people plausibly speak and narrate in this children's-book setting: natural idiom, an age-appropriate voice, clear actions, believable motives, and a readable storytelling rhythm. Do not optimize for an AI detector, random imperfections, slang density, or a numerical score. A rude but believable child's line may score higher than a perfectly polite adult lecture.

Use the selected corpus's broad literary features, not copied phrases or imitation of a named author's individual style. Preserve the user's premise, family boundaries, characters, and intended audience. Naturalization must not dilute the conflict or add unrelated adventures.

## 1. Calibrate against primary texts

Read two or three relevant original stories or substantial passages in `origin/`, including dialogue and narration; do not rely on summaries alone. Choose by the kind of interaction being written, not only by matching subject matter. Record the exact source paths and a few useful observations: sentence rhythm, repetition, everyday vocabulary, child attention, adult responses, and how feelings are shown through action.

These are comparisons, not infallible models. Do not import an original's awkward wording or unsuitable disciplinary device merely because it is canonical. Do not force every story into the same tense or plot. For a translated edition, assess idiom in the target language and state any lack of comparable source-language evidence rather than pretending a Russian reference proves natural English or Serbian.

## 2. Freeze and inspect every paragraph

After drafting the complete story and provisional scenes, preserve an identifiable baseline: a commit, content hash, or dated draft with its full text in the report. Number every prose paragraph and dialogue turn by scene and paragraph. Include brief connective sentences; exclude headings and production metadata. Do not silently select only bad examples.

Read each paragraph in the surrounding scene, then read the whole story with read-aloud rhythm in mind. Check:

- **Speech:** Would this speaker actually say this now? Look for translation-like idioms, abstract permissions, polished therapeutic speeches, catalog descriptions, adult vocabulary in a young child's mouth, and repeated stock formulas. Prefer ordinary concrete speech, not uniformly clipped dialogue.
- **Intent:** Does a question arise from the child's interest, or only invite the adult's prepared moral? Does a sibling want something, or has the author recruited them to teach a lesson? Keep recognizable impulsiveness, distraction, and imperfect understanding without making children foolish caricatures.
- **Narration:** Replace unsupported motive labels and reports of pedagogically correct behavior with observable actions where useful. Keep evocative detail that contributes to the scene; remove decorative detail that obscures what happens. Do not flatten all narration into dialogue.
- **Knowledge and continuity:** Can a character know, remember, compare, or notice this? Track speaker, addressee, pronouns, objects, location, sequence, and time. Check that an action has not already finished before its description begins, and that the ending does not introduce unexplained furniture or participants.
- **Emotional causality:** Allow a reaction and a transition rather than an instant conversion into a model pupil. Show recognition, repair, or changed behavior without making every character explain the lesson. Warmth and gratitude need not mean pretending to like everything.
- **Reading mechanics:** Check dialogue punctuation, the boundary between speech and narration, repetition, breath length, and whether a picture-dependent action is actually established in the text.

## 3. Score with reasons, not false precision

Use a subjective 1–10 editorial scale:

| Score | Interpretation |
|---|---|
| 1–2 | Incomprehensible or implausible as this speaker's speech or this scene's narration. |
| 3–4 | A conspicuous calque, contradiction, or serious voice mismatch. |
| 5–6 | Understandable but visibly manufactured: an adult outline, strained wording, or a setup for a lecture. |
| 7 | Mostly workable, with noticeable authorial prompting or awkwardness. |
| 8 | Natural with a small, identifiable stylistic or genre compromise. |
| 9 | Convincing in this particular context. |
| 10 | Especially apt; revision would be more likely to damage it than improve it. |

Explain the specific observation behind each score, including why strong paragraphs should remain unchanged. Distinguish awkward language from a character's intentionally unreasonable behavior. Do not award a score for moral correctness, length, or agreement with the lesson.

## 4. Revise and reread in context

Revise paragraphs scoring 7 or below and any other passage affected by the changes. If a low score reflects a necessary user constraint rather than a fixable sentence, retain it only with an explicit explanation; do not silently raise it. Review 8s for useful improvements, retaining justified genre compromises. Preserve strong paragraphs instead of rewriting to meet a change quota.

After revision, score the actual new text and reread the entire narrative. Check neighboring turns, the payoff, the child's motivation, and illustration continuity again: a locally smoother sentence can create a new contradiction elsewhere. If paragraphs split, merge, move, appear, or disappear, map baseline IDs to final IDs and assess every final paragraph too.

Aim for convincing language, not universal 10s or a prescribed mean. Do not raise scores just because the text is your own rewrite, add filler to boost an average, or keep revising solely to increase a number. Stop when identified fixable problems are resolved, the whole story reads coherently, and remaining compromises are stated honestly. A self-review is not independent validation; never claim a second reviewer or human read-aloud test that did not happen.

## 5. Save the editorial deliverable

Store the report under `docs/<story-id>-editorial-review.md` (add a locale suffix for additional editions). Reuse an existing report for that story when it serves this purpose; do not create a duplicate merely to rename it. Keep story-specific prose and scores out of the skill itself.

Include:

- Purpose, date, editor, story/edition path, baseline identity, source paths, and the scale's subjective nature.
- One entry per baseline paragraph: ID, full original text, score before, concrete observation, revised text or explicit decision to keep it, and score after. Add final-ID mappings and entries for new paragraphs when needed.
- A concise whole-story assessment: voice, flow, emotional plausibility, preserved premise, and remaining compromises. A collection of good isolated sentences is not enough.
- Coverage counts, number revised/retained, and optionally an approximate mean before/after. If reporting a mean, state that equal paragraph weights and self-assessment limit its meaning; it is not a measured improvement in human authorship.

Link the report from the story's `design-notes.md` and `validation.md`; register it in `docs/artifact-registry.md`. The report must describe the delivered text, not a superseded intermediate draft. Verify paragraph coverage and before/after correspondence; scripts may check coverage and synchronization, but must not invent literary scores.

## 6. Release the reviewed text

For a new book, complete this gate before generating the character anchor, cover, and scenes. Finalize the scene plan from the reviewed text. For an existing illustrated book, inspect affected images and retain them when they still fit; do not regenerate an entire visual set for a dialogue edit.

Synchronize the final `story.md`, `book.json`, scene plan, relevant descriptions, and report. If any prose changes afterward, refresh the affected review entries and reread their context. Rebuild changed editions, verify the actual revised paragraphs in EPUB/PDF and the HTML reader, and inspect pages whose text flow changed. Technical build success does not substitute for this literary gate.
