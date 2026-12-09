# Constitution reader — decisions (round 1, 2026-12-10)

Page: `design/reader/reader.html`. Kit: `design/_kit/kit.css`.

## 1. First screen → all three, combined (owner: "all of them")

The reader (1A) is the first screen: date control on top, contents on one
side, the article's history on the other. The other two become their own pages:

- **1B → "التعديلات" page:** the amendment timeline, with counts, article chips
  and each article's change.
- **1C → search page:** opened from the top-bar search box. With no query it
  shows suggestions and browsing by part.

This split is the agent's reading of "all of them". Making 1B or 1C the
landing page instead is a one-line change to the default route.

## 2. Showing changes → 2A Marks in the text

Each amended article has a "التغييرات" toggle, off by default. It marks deleted
and added words against the previous version. Rejected:
- 2B: switching versions leaves the reader to find the difference by memory.
- 2C: shows the text twice and buries the changed phrase on a phone.

## 3. Interface language → Arabic only

Rejected: an English switch, because there's no English text to read yet.

## Agent's calls (not decided by the owner)

- A static, single-file site generated from the git history by
  `tools/site.py`. No server; it opens from disk or any static host.
- Word diffs are computed at build time.
- Search runs in the browser with Arabic letter normalization:
  أ/إ/آ→ا, ى→ي, ة→ه, diacritics dropped, Arabic-Indic digits → Western.
- Fonts load from Google Fonts (Noto Naskh Arabic, IBM Plex Sans Arabic),
  with system fallbacks.

## Tokens marked NEW to add to the app

All of `kit.css`. The project had no design system before this.
