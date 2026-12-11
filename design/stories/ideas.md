# Stories and visualisations: catalogue of ideas (round 0)

Ideation only, no UI code. Every number here was computed from the repo's data
(`data/documents.json`, `conf/base/parameters_timeline.yml`,
`data/crosscheck.json`). The appendix explains how, and `findings.json` has the
same numbers as data, with the script that made each one. Scripts are kept
outside the repo (`stories-*.py` in the session scratchpad).

All views have to work as static HTML with the data inlined, in Arabic RTL, in
light and dark (`design/_kit/kit.css` tokens: `--ins`, `--del`, `--amend`,
`--accent`).

**A design decision that comes before any mockup: which way does time run?** In
an RTL page a timeline can run right to left, with 1923 on the right, matching
the reading order. Or it can run left to right like a number line, which is how
most Arabic news graphics draw time. Pick one rule and use it in every view.
The sketches below put 1923 on the right.

---

## Ranked shortlist

Ranking = story value × feasibility. I picked the first five to mock up because
together they give the site a backbone (1), a headline story (2), the
linguistic feature the owner asked for (3), the base for the semantic feature
(4), and a personal hook that people share (5). All five run on data that is
already in the repo or that one pipeline node can derive.

| # | Idea | Story value | Feasibility | Effort |
|---|---|---|---|---|
| 1 | **Century strip**, شريط القرن (idea 1) | high: every other view hangs off it | data in repo | S |
| 2 | **The presidency clock**, ساعة الرئاسة (idea 2) | very high | 8 article texts, read by hand | S |
| 3 | **Words that come and go**, كلمات تأتي وتذهب (idea 3) | high; the owner asked for it | one pipeline node | M |
| 4 | **The lineage river**, نهر النصوص (idea 4) | high; groundwork for semantic matching | similarity node, already prototyped | M |
| 5 | **The constitution on your date**, الدستور يوم ميلادك (idea 5) | high reach, low cost | reuses the reader | S |

Runners-up, worth doing right after: **The Senate's return** (idea 6), **How
much did each amendment change** (idea 7) and **Article 2's journey** (idea 9),
all small, sharp scrollytelling pieces built from the shortlisted components.

Why not the others first: the structure treemap (idea 8) needs the crumb
categories cleaned up first (see the 1930 anomaly). The power-balance view
(idea 11) is the strongest story but the easiest to misread, so it should come
after the neutral views have set the tone. Semantic embeddings (idea 14) need
model work; idea 4 shows the value first with plain string similarity.

---

## The ideas

Effort: S ≈ a day, M ≈ a few days, L ≈ a week or more or needs new sourcing.
Data: **repo** (already there), **node** (derivable by a new pipeline node),
**new** (new sourcing or model work).

### 1. Century strip · شريط القرن
- **Story:** For 103 years Egypt has had eight constitutions, three of them
  provisional, and four stretches with none.
- **Form:** One horizontal band, 1923 to today. Each constitution is a coloured
  segment, gaps are hatched, and amendments are ticks whose height is the words
  changed. It's a reusable component: the header of every story and the date
  control of the reader.
- **Evidence:** 2,548 days without a constitution in force, which is 6.7% of
  1923-04-19 to 2026-12-11. The gaps were 377 days (1934-35), 1,291 (1952-56),
  681 (2011-12) and 199 (2013-14). The longest-lived single text is the 1971
  constitution as amended in 1980: 9,135 days (25 years). The shortest is 2012:
  190 days.
- **Data:** repo (the timeline).
- **Effort:** S.
- **Risks:** The 1935 restoration only took effect when Parliament met in 1936,
  and some dates are promulgation rather than in-force dates. Show the
  `date_note` uncertainty, for example as a soft edge. The gaps had
  constitutional declarations, which aren't in the data yet, so call them "no
  constitution" and not "no law".
- **Sketch:**
  ```
  2026 ◄─────────────────────────────────────────────────────── 1923
  |▓▓▓2014▓▓▓|//|2012|////|▓▓▓▓▓▓▓▓▓▓ 1971 ▓▓▓▓▓▓▓▓▓|64|58|56|/////|▓▓▓ 1923 ▓▓▓|//|1930|▓1923▓|
       ▲2019                   ▲2007 ▲2005 ▲1980        ▲1969            ▲1951
  ```

### 2. The presidency clock · ساعة الرئاسة
- **Story:** How long a president may serve, and how many times, has been
  rewritten six times.
- **Form:** A stepped line or step chart: the y-axis is the maximum years in
  office the text allows (term × allowed terms, ∞ where there's no limit), the
  x-axis is the century strip. Each step opens the article text with a word
  diff.
- **Evidence:** The term was 6 years in 1956 (art. 122) and 1964 (art. 103),
  with no re-election limit found. 1958 has no term article. In 1971 it was 6
  years plus one more consecutive term (art. 77). The 1980 amendment changed
  "لمدة تالية ومتصلة" to "لمدد أخرى", which removed the limit. 2012 set 4 years
  with one re-election (art. 133), and 2014 kept that (art. 140). 2019 changed
  it to 6 years, at most two consecutive terms, and added transitional art.
  241 bis: the current term ends six years after the 2018 election, with one
  more re-election allowed.
- **Data:** repo. The 8 article texts are picked by hand; a small YAML of
  (date, term, limit, article) is enough.
- **Effort:** S.
- **Risks:** This is the most politically sensitive view. Stick to quoting text.
  No faces or names, and no "who benefited". "No limit found" is a reading of
  the text: say "the text sets no limit". Show 241 bis as a transitional
  provision, apart from the general rule.
- **Sketch:**
  ```
  حدّ                    ∞ ┤        ┌───────────────┐
  الولاية           12 سنة ┤──┐  ┌──┘               │        ┌──
  (المدة×المرات)    8 سنوات ┤  │  │                  └─┐ ┌────┘
                           1956 1971 1980           2012 2014 2019
  ```

### 3. Words that come and go · كلمات تأتي وتذهب
- **Story:** The vocabulary shows each era: the king gives way to the
  president, socialism rises and disappears, and the woman, the Nile, torture
  and terrorism arrive late.
- **Form:** Small multiples, one sparkline per term on a shared time axis,
  sorted by when the term first appears. Below them, a search box ("type any
  word") draws the same sparkline for any term, counted in the browser on the
  inlined, normalised text, with per-10k-word normalisation as a toggle.
- **Evidence** (counts in the original texts):
  - الملك (the King, as a standalone word): 49 in 1923, 1 in 1956, 0 in 2014.
  - رئيس الجمهورية: 0, then 39 in 1956, then 94 in 2019.
  - اشتراكي: first in 1964 (9), peaks in 1971 (16), 1 in 2007, then 0.
  - المرأة: first in 1971 (art. 11, "دون إخلال بأحكام الشريعة الإسلامية"),
    7 in 2014, all in art. 11.
  - البيئة: first in 2007. النيل: first in 2012.
  - التعذيب: first in 2012 (art. 36). 2014 has it in arts. 52 and 55.
  - إرهاب: first in 2007 (art. 179), 0 in 2012, back in 2014 (art. 237).
  - القانون: 52 to 177.
  - حرية/حريات: 8 to 37.
  - حق/حقوق: 27 to 99.
- **Data:** node. A term-count node over `documents.json`; the browser-side
  search needs only the normalised text, about 2.7 MB raw, much less if only
  in-force texts are inlined.
- **Effort:** M.
- **Risks:**
  - Raw counts track text length: 2014 is 3× as long as 1923. Default to per-10k
    words, or show both.
  - The regexes are crude: no stemming. ملك also means "property", which is why
    the raw count is 4 in 2014. Publish each term's pattern next to its chart.
  - An OCR word split such as `الس يدة` in 2014 can hide a word.
  - A word count is not a measure of importance or of practice.
- **Sketch:**
  ```
  الملك         ███▇▁▁▁▁▁▁▁
  رئيس الجمهورية ▁▁▅▄▆▇▇█▇▇█
  اشتراكي       ▁▁▁▁▅█▇▁▁▁▁
  المرأة        ▁▁▁▁▁▂▂▂▃██
  [ ابحث عن كلمة… ]  → draws its own row
  ```

### 4. The lineage river · نهر النصوص
- **Story:** Some constitutions copied their predecessors and others started
  over. You can see the borrowing.
- **Form:** An alluvial or sankey chart. Columns are the 8 constitutions.
  Between neighbours, the flows are near-verbatim (≥0.8), adapted (0.5-0.8) and
  new. Click a flow to list the article pairs with a word diff.
- **Evidence** (articles of the new text matched to the predecessor):

  | Pair | Near-verbatim | Adapted | New | Renumbered verbatim |
  |---|---|---|---|---|
  | 1923→1930 | 118 / 156 | 17 | 21 | 46 |
  | 1923→1956 | 7 / 196 | 19 | 170 | |
  | 1956→1958 | 50 / 73 | 9 | 14 | |
  | 1958→1964 | 45 / 169 | 10 | 114 | |
  | 1964→1971 | 42 / 193 | 46 | 105 | |
  | 2007→2012 | 15 / 236 | 46 | 175 | |
  | 2012→2014 | 58 / 247 | 74 | 115 | |
  | 2007→2014 | 15 / 247 | 44 | 188 | |

  So 2014 owes more to 2012 than to 1971/2007.
- **Data:** node: pairwise article similarity, token SequenceMatcher with a
  Jaccard prefilter, already prototyped. Later swap in embeddings (idea 14).
- **Effort:** M.
- **Risks:** String similarity misses paraphrase and counts boilerplate as
  kinship. The thresholds are arbitrary; show them. Compare with the nearest
  predecessor in force, not only the previous constitution, because 1964
  borrows from both 1956 and 1958.
- **Sketch:**
  ```
  1923 ══╗1930   1956 ══╗1958══╗1964══╗1971 …… 2007  2012 ══╗2014
         ╚═118═        ╚═50══  ╚═45══ ╚═42═        ─15─  ╚═58═╝
     (thin grey = "new")
  ```

### 5. The constitution on your date · الدستور يوم ميلادك
- **Story:** Pick a date, such as your birthday, and see which constitution
  governed Egypt that day and what one article said.
- **Form:** A card: date input, the constitution's name and age that day, one
  chosen article (art. 1 by default, or a topic such as "your rights", "the
  president's term", "religion"), with "open in the reader" and "download as
  image" buttons. On a gap date it says so plainly: "no constitution in force;
  governed by a constitutional declaration".
- **Evidence:** The file `art-001.md` held 10 distinct texts. Art. 1 went from
  "حكومتها ملكية وراثية" (1923) to "جمهورية ديمقراطية" (1956) to "دولة
  ديمقراطية اشتراكية" (1964), to "ديمقراطى اشتراكى" (1971) and "اشتراكى
  ديمقراطى" (1980; the order of the two words swapped), to "يقوم على أساس
  المواطنة" (2007), and to "لا ينزل عن شىء منها" (2014), which echoes 1923's
  "لا ينزل عن شيء منه". Someone born in 1953, 2011-12 or the second half of
  2013 gets the gap answer: 2,548 days in all.
- **Data:** repo. The reader already resolves a date.
- **Effort:** S.
- **Risks:** Article numbers aren't stable across constitutions: "article 140
  on your birthday" means a different topic in different eras. So offer topics,
  not numbers, outside the reader. Image export must render Arabic correctly.
- **Sketch:**
  ```
  ┌───────────────────────────────┐
  │ يوم ١٤ مارس ١٩٧٥               │
  │ دستور 1971 — عمره ٣ سنوات       │
  │ المادة 1: «جمهورية مصر العربية  │
  │  دولة نظامها ديمقراطى اشتراكى…» │
  │ [افتح في القارئ] [حفظ كصورة]    │
  └───────────────────────────────┘
  ```

### 6. The Senate's return · عودة مجلس الشيوخ
- **Story:** A 1923 sentence came back almost word for word in 2019, along with
  the chamber it was about.
- **Form:** A short scrollytelling essay. The century strip lights up the upper
  house's life: the 1923 Senate, absent 1952-1980, the Shura Council 1980-2013,
  abolished 2014, the Senate 2019. It ends on the two sentences side by side
  with a word diff.
- **Evidence:** Upper-house mentions run 19 (1923), 0 (1956-1971), 16 (1980),
  42 (2012), 2 (2014), 13 (2019). The closest 1923 sentence in all of 2019 is
  art. 92, "لا يجوز الجمع بين عضوية مجلس الشيوخ ومجلس النواب", matched to 2019
  art. 252 (similarity 0.842). Runner-up: the majority-vote rule, 1923 art. 100
  to 2019 art. 121 (0.773). Of the 244 sentences of 1923, only 1 survives at
  ≥0.8 in 2019, against 132 in 1930.
- **Data:** repo plus the similarity node.
- **Effort:** S-M.
- **Risks:** "Survives" here means textual likeness, not legal continuity or
  intent. Sentence splitting is naive (`. ؛ :` and newlines).
- **Sketch:**
  ```
  1923 م92  لا يجوز الجمع بين عضوية مجلس الشيوخ و‑‑‑‑‑‑ مجلس النواب
  2019 م252 لا يجوز الجمع بين عضوية مجلس الشيوخ و[عضوية] مجلس النواب
  ```

### 7. How much each amendment changed · وزن كل تعديل
- **Story:** Amendments range from a 15-word addition to a rewrite of a fifth
  of the text.
- **Form:** Bars on the century strip, height = words added plus removed, split
  into ins (green) and del (red) using the kit's `--ins`/`--del`. A drill-down
  lists the articles, heaviest first.
- **Evidence:**

  | Amendment | Articles | Words removed | Words added | Share of base text |
  |---|---|---|---|---|
  | 1951 | 2 | 22 | 15 | 0.8% |
  | 1969 | 1 | 0 | 15 | 0.4% |
  | 1980 | 23 | 108 | 659 | 13.6% |
  | 2005 | 2 | 63 | 632 | 11.2% |
  | 2007 | 34 | 402 | 951 | 20.0% |
  | 2019 | 22 | 89 | 672 | 6.4% |

  2005 touched only 2 articles, but art. 76 alone grew from 63 to 618 words.
- **Data:** repo (`history-report.json`), plus a word-diff node.
- **Effort:** S.
- **Risks:** Word volume isn't legal weight: the 1980 change of one letter, "مصدر
  رئيسى" to "المصدر الرئيسى", is tiny in words and large in meaning. Pair the
  bars with a "small change, big effect" callout so the chart doesn't teach the
  wrong lesson.
- **Sketch:**
  ```
  2019 ▇▇▇▁   2007 ███████▂▂   2005 ▇▇▇▇▇▁   1980 ▇▇▇▇▇▁   1969 ▏   1951 ▏
  ```

### 8. The shape of a constitution · هيكل الدستور
- **Story:** The texts grew threefold, and where the words go shifted from
  parliament toward rights and the society chapters.
- **Form:** Small-multiple treemaps, one per constitution, with area = words.
  Rectangles are parts or chapters, coloured by category: rights, executive,
  legislature, judiciary, security, independent bodies, state and society,
  general. Each tile is sized by the text's total words, so growth shows too.
- **Evidence:**
  - Size: 4,432 words in 1923 (no preamble), 13,334 in 2019 including a
    795-word preamble, so 3.0×. 1958 is the shortest at 1,551.
  - Mean article length: 26.1 to 48.8 words.
  - Share of article words, 1923 to 2019:
    - legislature: 34.6% to 17.4%
    - rights: 8.8% to 18.4%
    - state and society: 0.5% to 17.6%
    - independent bodies: 0 to 6.9%
    - security: 0.6% to 3.2%
- **Data:** node. It needs a hand-curated crumb→category table (a parameters
  YAML): the keyword rules I used are fragile.
- **Effort:** M.
- **Risks:** Categories are editorial choices, so publish the mapping. 1923 and
  1930 put the King and ministers in one chapter, and 2012 has no separate
  president chapter, so "head of state" can't be separated consistently; I
  merged it into "executive". The 1930 crumbs are wrong for arts. 80-112 (see
  anomalies).
- **Sketch:**
  ```
  1923 [ برلمان ███████ | ملك ووزراء █████ | عام ███ | حقوق █ ]
  2019 [ تنفيذية ████ | حقوق ████ | مجتمع ████ | برلمان ███ | … ]
  ```

### 9. Article 2's journey · رحلة "الإسلام دين الدولة"
- **Story:** The same sentence moved from the back of the constitution to the
  front, and then gained a clause.
- **Form:** One sentence tracked across the texts. Each text is a vertical bar
  of its articles, with a dot at the sentence's position, drawn as a "rising"
  path. Then the clause's text diff: no sharia (before 1971), "مصدر رئيسى"
  (1971), "المصدر الرئيسى" (1980), and 2012's art. 219 defining "principles".
- **Evidence:** Art. 149 of 170 (1923), 138 of 156 (1930), 3 (1956), absent
  (1958), 5 (1964), 2 (1971 onward). The 1980 change is two letters (ال) on one
  word.
- **Data:** repo.
- **Effort:** S.
- **Risks:** Highly sensitive. Quote, don't interpret. Position in the text is a
  drafting fact and implies nothing about weight. Say plainly that 1958 has no
  such article in this text.
- **Sketch:**
  ```
  1923 ·····················●(149)
  1930 ··················●(138)
  1956 ●(3)   1964 ●(5)   1971→ ●(2)
  ```

### 10. "As regulated by law" · "وفقًا للقانون"
- **Story:** More and more of each constitution hands the detail to ordinary
  law.
- **Form:** A line or dot plot of delegation phrases per article. Clicking a
  rights article highlights its delegation clause in the text.
- **Evidence:** "By law" phrases (ينظمه القانون, وفقا للقانون, بقانون, في حدود
  القانون …) per article: 0.18 (1923), 0.32 (1956), 0.37 (1971), 0.42 (2007),
  0.49 (2012), 0.64 (2014), 0.63 (2019). Total القانون: 52 to 177.
- **Data:** node.
- **Effort:** S.
- **Risks:** Delegation is normal constitutional drafting. It can mean "a right
  limited by law" or "a right the legislature must implement". Don't frame it as
  clawback without a legal reading. A good place for an expert note.
- **Sketch:** `0.18 ●──────●───●──●──●───────● 0.64`

### 11. Power balance (proxies) · ميزان السلطات
- **Story:** How often the text speaks of the head of state compared with
  parliament, and how many powers it gives each, by era.
- **Form:** A diverging dot plot per constitution: articles naming the head of
  state on one side, articles naming parliament on the other, with "grants"
  (للملك / لرئيس الجمهورية …) as a second mark.
- **Evidence:** Grants to the head of state: 9 (1923), 15 (1964), 18 (1971),
  23 (2007), 12 (2012), 20 (2014), 23 (2019). Articles naming the head of state
  compared with parliament: 39/79 (1923), 49/55 (1971), 56/68 (2007), 46/59
  (2012), 48/72 (2019).
- **Data:** node. A serious version needs a hand-coded list of powers per
  article (who appoints, dissolves, vetoes, declares emergency), which is an
  annotation project.
- **Effort:** M with the proxies; L done properly.
- **Risks:** The highest risk of misreading. Mentions aren't powers, and powers
  on paper aren't practice. Publish it only with the method beside it, or wait
  for coded annotations. Keep the tone neutral.
- **Sketch:** `رئيس ●────┼────● برلمان` per row.

### 12. The longest article · أطول مادة
- **Story:** One article, presidential elections, grew to be the size of a
  small constitution.
- **Form:** A "ruler" graphic: the typical article (26-49 words) next to art.
  76 of 2005 (654 words) and 2007 (687), drawn as stacked lines of text. Lead-in
  to the 2005 amendment.
- **Evidence:** The longest article in 1971-1980 was 124 words. In 2005 art. 76
  became 654 words, about 10% of the entire text (6,771 words). In 2014 the
  longest is art. 54 at 162 words.
- **Data:** repo.
- **Effort:** S.
- **Risks:** Length as a "story" can read as mockery. Present it as drafting
  history.
- **Sketch:** `███ (متوسط)  ████████████████████████████ م76 (2005)`

### 13. What we're sure of · مدى ثقتنا في النص
- **Story:** Not every word here is equally certain, and the site should show
  where.
- **Form:** A provenance band under the century strip: Wikisource,
  AI-transcribed from scan, cross-checked or not. In the reader, a quiet dot per
  article coloured by OCR agreement, with "the 14 articles to proofread first".
- **Evidence:** 1956 (4,073 words) and 1964 (3,841) are 100% AI transcription
  of scans, not yet checked by a person. 1971-2005 are a mix: 1,297 to 1,936
  scan-transcribed words in each version. Cross-check medians: 0.995 (1923),
  0.994 (1930), 1.0 (1956), 1.0 (1964). Flagged articles: 14, 10, 5 and 11. The
  1971/1980/2005 transcriptions have no cross-check at all. Nothing is checked
  against the Official Gazette yet.
- **Data:** repo.
- **Effort:** S.
- **Risks:** Low similarity is often OCR misalignment (1923 art. 77 against OCR
  art. 76), not an error, so word it as "check here first".
- **Sketch:** `1923 ░░░(ويكي مصدر)░░ 1956 ▒▒(نسخ آلي من صورة)▒▒ … 2014 ░░(مسودة الاستفتاء)░░`

### 14. Matching articles across eras (semantic) · المواد المتقابلة
- **Story:** "Where did this article go?" For any article, its counterparts in
  every other constitution, even when reworded.
- **Form:**
  - In the reader, a "في الدساتير الأخرى" panel: the closest article in each
    constitution, with a similarity bar, side by side on demand.
  - Globally, a matrix (articles × constitutions) or a topic map from a 2-D
    projection of all ~1,800 articles, coloured by era.
- **Evidence:** String similarity already finds 118/156 near-verbatim pairs for
  1923→1930 and 58/247 for 2012→2014, but only 7/196 for 1923→1956, where the
  wording changed. Paraphrase needs embeddings.
- **Data:** new: an offline embedding run with an open-weight multilingual
  model (e.g. a multilingual-e5 or BGE-M3 class model), vectors committed as
  `data/embeddings/*.npy` plus a top-k neighbour JSON. Only the neighbours are
  inlined in the site.
- **Effort:** L (model run, evaluation on a hand-labelled sample of ~50 pairs,
  thresholds).
- **Risks:**
  - Embeddings match topic, not legal effect.
  - Models trained on modern standard Arabic may weight 1923 phrasing poorly.
  - OCR noise.
  - Always show the texts, never only a score.
  - The model must be open-weight and run locally, which the owner's data rule
    requires.
- **Sketch:**
  ```
  م 140 (2019) رئيس الجمهورية: مدة الولاية
   ├ 2014 م140 ████████ 0.93
   ├ 2012 م133 ███████  0.88
   ├ 1971 م77  █████    0.71
   └ 1923 —   (لا مقابل)
  ```

### 15. Strata of one article · طبقات المادة
- **Story:** Each article file is a core sample: layers of text laid down by
  each regime.
- **Form:** "Geology". For one file (`art-001.md`), the stacked versions run
  bottom to top, oldest at the bottom. Each layer is drawn as its words, with
  words carried over shown continuously and changed words in strata colours.
- **Evidence:** `art-001.md` held 10 distinct texts. Arts. 4, 5, 30, 33, 37,
  56 and 59 held 9 each. On average a file held 5.82 texts across 258 file
  numbers; 73 numbers exist in all 8 constitutions.
- **Data:** repo (git history or `documents.json`).
- **Effort:** M.
- **Risks:** The same number means unrelated topics across constitutions, so
  the "core sample" metaphor holds only within one constitution's amendments.
  Use it for the 1971 chain (1971 to 2007) and 2014 to 2019, or across
  constitutions only via idea 14's matches.
- **Sketch:**
  ```
  2014 ▤▤▤▤▤▤▤▤ لا ينزل عن شىء منها …
  2007 ▥▥▥▥▥ المواطنة …
  1980 ▦▦▦ اشتراكى ديمقراطى
  1971 ▦▦▦ ديمقراطى اشتراكى
  1923 ▧▧▧▧ ملكية وراثية
  ```

### 16. Arrivals board · لوحة الوصول
- **Story:** A "firsts" timeline: the first constitution to mention women, the
  environment, the Nile, torture, terrorism, the Constitutional Court and so on.
- **Form:** A vertical timeline of first appearances, each with the founding
  sentence quoted. It pairs with idea 3's sparklines.
- **Evidence:**
  - Woman: 1971, art. 11.
  - Environment: 2007.
  - Nile and torture: 2012 (art. 36).
  - Terrorism: 2007, art. 179. It replaced the "Socialist Prosecutor" (المدعى
    العام الاشتراكى), so the chapter title itself changed in 2007.
  - Supreme Constitutional Court chapter: 1971.
  - Press Authority chapter: 1980 (Part Seven).
  - A whole part for independent and oversight bodies: 2012 (7.1% of words).
- **Data:** node (term counts plus "first article").
- **Effort:** S.
- **Risks:** "First mention" depends on the regex and on OCR. Some concepts
  appear under other words: women may be implied by "المواطنين".
- **Sketch:** `1971 ● المرأة (م11) — 2007 ● البيئة / الإرهاب — 2012 ● النيل / التعذيب`

### 17. Maps: borders of the text · خرائط
- **Story:** The constitution's reach changed: 1923 reserved Egypt's rights in
  Sudan, 1951 made the king "King of Egypt and Sudan", and 1958 covered Egypt
  and Syria.
- **Form:** Three small locator maps: 1923-51, 1951-52, 1958-61. Each has the
  quoted article (1923 art. 159, 1951 arts. 159-160, the 1958 text) and nothing
  else.
- **Evidence:**
  - 1923 art. 159: "بدون أن يخل ذلك مطلقا بما لمصر من الحقوق في السودان". 1951:
    "مصر والسودان وطن واحد"; art. 160, "الملك يلقب بملك مصر والسودان".
  - 1958: "سوريا/الإقليم" 10 mentions.
- **Data:** new (simple boundary shapes, public domain; small).
- **Effort:** M.
- **Risks:** Maps of claimed territory are sensitive. Show what the text says,
  not borders as fact, and never imply present-day claims. The data here is
  thin (3 articles), so keep it a side panel and not a feature.

### 18. Preambles side by side · المقدمات
- **Story:** Who speaks? "We, the people…" Preambles grew from 296 words (1956)
  to 451 (2012) and 795 (2014).
- **Form:** Parallel columns with term highlights, or a word cloud alternative:
  the top distinctive words per preamble by log-odds.
- **Evidence:** Preamble words: 1956: 296; 1964: 258; 2012: 451; 2014/2019: 795.
- **Data:** repo, but incomplete. 1923, 1930, 1958 and especially 1971 have no
  preamble in the data, and the 1971 preamble is well known. That needs new
  sourcing first.
- **Effort:** S once sourced.
- **Risks:** A partial set invites a false comparison. Don't publish it until
  1971 is in.

### 19. Poster: 103 years on one sheet · ملصق الدساتير
- **Story:** The whole history at a glance, printable at A2.
- **Form:** Static SVG or PDF. The century strip runs at the top. Below it, one
  column per constitution: its article 1 quoted, a treemap of its structure, its
  word count, and the key amendments. The footer carries the data-quality
  statement.
- **Data:** everything above; a generator in `tools/`.
- **Effort:** M.
- **Risks:** A print outlives fixes, so put a build date and version on it.

### 20. Shareable cards · بطاقات للمشاركة
- **Story:** One fact, one card: "Constitution of 2012: in force for 190 days".
- **Form:** Generated PNG or SVG cards in the kit's style, from `findings.json`,
  each linking to the reader at the right date and article.
- **Evidence:** any finding, e.g. 190 days, 654 words, 2,548 days without a
  constitution.
- **Data:** node (a render step).
- **Effort:** S-M.
- **Risks:** Facts out of context travel. Each card carries its source line and
  the "not yet checked against the Gazette" caveat.

### 21. Diff timelapse · فيلم التعديلات
- **Story:** Watch the text rewrite itself, amendment by amendment.
- **Form:** An auto-playing reader view that steps through events, animating
  word insertions and deletions in the article list. Pauses on gaps (an empty
  page). Can export to video.
- **Data:** repo (diffs already computed for the site).
- **Effort:** M.
- **Risks:** Motion needs a reduced-motion fallback. Replacements between
  constitutions are whole-text, so animate those as a page turn, not as a diff.

### 22. Sonification · صوت التاريخ
- **Story:** Hear the century: a tone per day in force, silence for the gaps,
  and a chord per amendment, louder for more words changed.
- **Form:** A 60-second WebAudio piece next to the century strip.
- **Evidence:** It uses the gap and amendment-size numbers.
- **Data:** repo.
- **Effort:** S-M.
- **Risks:** A novelty with little explanatory value; accessibility is mixed.
  Low priority.

### 23. Laws and the Gazette network (later) · شبكة التشريع
- **Story:** Once laws and Gazette issues are in, show which constitutional
  articles delegate to which laws ("ينظمه القانون"), and when those laws came.
- **Form:** A bipartite graph or matrix of articles × laws, and a "promise
  kept?" lag chart: the date an article was delegated against the date the law
  was passed.
- **Evidence:** 162 delegation phrases in 2019, so there are many links to
  fill.
- **Data:** new (Gazette sourcing, law identification).
- **Effort:** L.
- **Risks:** Linking needs legal judgement, and a wrong link misinforms.

---

## Findings appendix

How I counted: I normalised the text lightly before every count. I removed
diacritics and tatweel, mapped أ إ آ ٱ to ا, ى to ي, ة to ه, ؤ to و and ئ to ي,
and turned Arabic-Indic digits into Western ones. A word is a run of Arabic
letters or digits after that. Counts are regex matches over the normalised
text, not lemmas. "Original texts" are c1923, c1930, c1956, c1958, c1964,
c1971, c2012 and c2014; the amended states are c1923_1951, c1964_1969, c1980,
c2005, c2007 and c2019. Data: `documents.json` as built on main (2026-12-11).
Each finding's id, values and script are in `findings.json`.

| id | Finding | Method |
|---|---|---|
| length_by_text | Articles / words: 1923 170 / 4,432; 1930 156 / 4,260; 1956 196 / 4,073 (+296 preamble); 1958 73 / 1,551; 1964 169 / 3,841 (+258); 1971 193 / 5,651; 1980 211 / 6,202; 2005 212 / 6,771; 2007 212 / 7,320; 2012 236 / 9,439 (+451); 2014 247 / 11,956 (+795); 2019 257 / 12,539 (+795) | word count per article |
| growth_1923_2019 | 4,432 to 13,334 words, 3.0× | incl. preamble |
| mean_article_length | 26.1 (1923), 20.8 (1956), 29.3 (1971), 40.0 (2012), 48.4 (2014), 48.8 (2019) words per article | |
| longest_article_ever | art. 76: 654 words (2005), 687 (2007); 1980's longest was 124 | |
| days_in_force | 1923 text 8,530 days (two periods); 1930 1,500; 1956 620; 1958 2,211; 1964 1,750 + 977; 1971 3,176; 1980 version 9,135; 2005 670; 2007 1,419; 2012 190; 2014 1,921; 2019 2,789 (to date) | event dates |
| gaps | 377 + 1,291 + 681 + 199 = 2,548 days, 6.7% of 37,857 | |
| amendment_size | see idea 7's table | difflib on token lists per article |
| term_counts | see idea 3; the full table is in findings.json (29 terms × 11 texts) | regex per term |
| king_refined | الملك as a word: 49 (1923), 1 (1956), 0 (2014) | word-bounded regex |
| presidential_term | see idea 2 | search plus reading |
| islam_article_migration | 149, 138, 3, (none), 5, 2, 2, 2 | substring |
| lineage_adjacent | see idea 4's table | Jaccard top-12, then SequenceMatcher ≥0.8 / ≥0.5 |
| survival_1923 | 1923 sentences (244) at ≥0.8 similarity: 1930 132, 1956 10, 1958 1, 1964 8, 1971 1, 2007 1, 2012 1, 2014 0, 2019 1 | sentence split on `. ؛ :` and newlines, ≥6 words |
| closest_1923_sentence_in_2019 | 1923/92 to 2019/252, 0.842; 1923/100 to 2019/121, 0.773; 1923/149 to 2019/2, 0.700 | |
| topic_share | see idea 8; rules in stories-09-misc.py | crumb keyword rules |
| power_proxies | see idea 11 | regex |
| by_law_delegation | 0.18 to 0.64 phrases per article | regex list in stories-07-topics.py |
| per_file_history | art-001: 10 texts; mean 5.82; 73 numbers in all 8 | set of normalised texts per event |
| provenance_words | 1956, 1964 100% AI-transcribed; 1971 1,297, 1980 1,381, 2005 1,936 scan-transcribed words | provenance field |
| crosscheck_summary | medians 0.995, 0.994, 1.0, 1.0; flagged 14, 10, 5, 11; no cross-check for the 1971-2005 transcriptions | crosscheck.json |
| firsts | woman 1971 art. 11; environment 2007; Nile 2012; torture 2012 art. 36; terrorism 2007 art. 179 (none in 2012, 2014 art. 237) | |
| upper_house | 19, 19→14 (1930), 0 (1956-71), 16, 27 (2007), 42, 2, 13 | regex الشوري / مجلس الشيوخ |

### Anomalies found while counting (for the owner)

1. **c1930 arts. 80-112 (33 articles) have the wrong chapter in their crumb.**
   They read "الفصل الثاني الملك والوزراء › الفرع الثاني مجلس النواب" (also
   "…الفرع الثالث أحكام عامة للمجلسين" and "…الفرع الرابع"). The Parliament
   chapter heading falls inside the gap that was filled from the scan (arts.
   57-79), so the Wikisource chapter label carries over. This affects the reader
   TOC and any structure view.
2. **c1958 has two parts numbered الباب الرابع** (نظام الحكم and أحكام عامة),
   followed by الباب الخامس. It's probably in the source; check it against the
   scan.
3. **c2019 art. 241 bis reads "رئيس المهورية"**: a typo in the Wikisource
   consolidation.
4. **c1923 art. 1 reads "ولا ينزل عن شيء ومنه"** where 1930 has "منه": probably
   a Wikisource typo.
5. **There are no preambles for 1923, 1930, 1958 or the 1971 chain.** The 1971
   preamble in particular is a known text that's missing. 2019's preamble is
   2014's by construction.
6. **The 1971, 1980 and 2005 scan transcriptions aren't in `crosscheck.json`**,
   so their quality is unmeasured.
7. **Most of the 1923 cross-check flags are OCR article-number offsets**, for
   example art. 77 against OCR art. 76. Treat them as alignment problems before
   text problems.
