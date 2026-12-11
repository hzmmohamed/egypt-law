# Story views: decisions (round 1)

Picked by the owner on 2026-12-11. **Status: approved as AI-generated drafts, not as
final narratives.** These views live on the `stories-draft` branch, and every view
must say on screen that it is an AI-generated draft not yet reviewed by a person. They
don't go to `main` until the owner reviews the narratives.

Review page: `design/stories/stories.html`. Ideas and numbers: `ideas.md`,
`findings.json`.

| # | Decision | Pick | Rejected |
|---|---|---|---|
| 1 | Which way time runs | **1A**: 1923 on the right, following the reading direction, as the live reader's date bar already does | 1B, 1923 on the left: breaks consistency with the reader |
| 2 | Century strip | **2A Band**: one thin band, a coloured segment per constitution, hatched gaps, amendment ticks; reused as every story's header and as the date bar | 2B Lanes: taller, and can't double as the date bar |
| 3 | Presidency clock | **3B Term blocks**: per constitution, the term length and allowed terms as blocks beside the quoted article, with no implied totals | 3A Step chart: needs "infinity" for "no limit", easy to misread |
| 4 | Words that come and go | **4A Sparklines** on the shared century axis, so durations and gaps stay to scale | 4B Heat table: time not to scale |
| 5 | Borrowing between constitutions | **5B Bars**: per pair, near-verbatim, adapted and new as bars; pairs open on tap | 5A River: costly, and poor on phones |
| 6 | The constitution on your date | **6A** Type a date | 6B Drag on the strip |

## Constraints carried into the build

- Neutral and factual. The presidency view quotes article text, with no names, faces or "who benefited".
- Every number is computed by a reproducible pipeline node (Kedro, as for the history), not typed in.
- Transcription caveats are shown where a text came from an AI transcription (1956, 1964, 1930 arts. 57-79, the 1971 original, the 1980 and 2005 amendments).
- A static, self-contained page with data inlined; Arabic RTL; light and dark; works at phone width; uses `design/_kit/kit.css`.

## Open questions

- Before any of this goes to `main`: the owner reviews each story's wording and framing.
- No new tokens beyond those listed as `NEW` in the review page's appendix.
