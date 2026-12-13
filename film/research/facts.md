# Fact sheet: what the film may claim

Every claim in the script must trace to a line here. Each fact has a tag:

- **verified**: from the project's data with the method stated, or a primary text, or (for
  foreign law) a source the research note `origins.md` read.
- **verified (scan)**: an AI transcription that I also read off the Gazette scan myself.
- **transcribed**: from `data/transcribed/*.yml`, an AI reading of a scan **not yet checked by a
  person**. Quote it carefully, and say so in the film's description.
- **uncertain**: don't put it on screen as fact.

Caveat for the whole sheet: the repo's texts are not yet checked against the Official Gazette
(README, "Limits"). Counts use the normalisation in `design/stories/findings.json`.

Sources used below: `D` = `data/documents.json`; `F` = `design/stories/findings.json` (finding id
in brackets); `T` = `conf/base/parameters_timeline.yml`; `O` = `film/research/origins.md`.

## A. The timeline (19 changes in force)

| # | Fact | Tag | Source |
|---|---|---|---|
| A1 | 1923-04-19: Constitution of 1923 (Royal Order 42/1923), 170 articles. | verified | T, F[length_by_text] |
| A2 | 1930-10-22: Constitution of 1930 replaces it (Royal Order 70/1930), 156 articles. | verified | T |
| A3 | 1934-11-30: the 1930 system ends; no constitution in force. | verified | T |
| A4 | 1935-12-12: the 1923 constitution is restored (Royal Order 118/1935; in force when Parliament meets, 1936). | verified | T, README |
| A5 | 1951-10-16: Law 176/1951 amends arts. 159-160; the King is titled "ملك مصر والسودان" (King of Egypt and the Sudan). | verified | T, D c1923_1951 art. 160 |
| A6 | 1952-12-10: the 1923 constitution falls (constitutional declaration); none in force until 1956-06-23. | verified | T |
| A7 | 1956-06-23: Constitution of 1956 by referendum, 196 articles. | verified (text transcribed) | T |
| A8 | 1958-03-05: Provisional Constitution of the United Arab Republic (with Syria), 73 articles. | verified | T |
| A9 | 1964-03-24: Provisional Constitution of 1964, 169 articles; amended 1969 (art. 94). | verified (text transcribed) | T |
| A10 | 1971-09-11: Constitution of 1971 by referendum, 193 articles. | verified | T |
| A11 | Amended 1980-05-22, 2005-05-26, 2007-03-27. | verified | T |
| A12 | 2011-02-13: 1971 constitution suspended (SCAF declaration); none in force until 2012-12-25. | verified | T |
| A13 | 2012-12-25: Constitution of 2012, 236 articles. | verified | T |
| A14 | 2013-07-03: 2012 constitution suspended (Armed Forces statement). | verified | T |
| A15 | 2014-01-18: Constitution of 2014, 247 articles; amended 2019-04-23 (257 articles after). | verified | T, F[length_by_text] |

## B. Time

| # | Fact | Tag | Source |
|---|---|---|---|
| B1 | 2,548 days with no constitution in force between 1923-04-19 and 2026-12-11: 6.7%. | verified | F[gaps] |
| B2 | The four gaps: 1934-35 (377 days), 1952-56 (1,291), 2011-12 (681), 2013-14 (199). | verified | F[gaps] |
| B3 | The 2012 constitution was in force 190 days. | verified | F[days_in_force] |
| B4 | The 1971 constitution as amended in 1980 stood unchanged 9,135 days (1980-05-22 to 2005-05-26), about 25 years. | verified | F[days_in_force] |
| B5 | The 1923 constitution was in force in two stretches: 1923-30 and 1935/36-52. | verified | T |

## C. Words that came and went

| # | Fact | Tag | Source |
|---|---|---|---|
| C1 | "الملك" (the King), as a standalone word: 49 times in 1923, 1 in 1956, 0 in 2014. | verified | F[king_refined] |
| C2 | "رئيس الجمهورية" (President of the Republic): 0 in 1923 and 1930; 39 in 1956; 70 in 1971; 94 in 2019. | verified | F[term_counts] |
| C3 | "اشتراكي" (socialist): first in 1964 (9), peaks in 1971 (16), 1 in 2007, 0 from 2012. | verified | F[firsts] |
| C4 | "التعذيب" (torture) first appears in 2012 (art. 36); in 2014 arts. 52, 55. | verified | F[firsts] |
| C5 | "المرأة" (woman) first appears in 1971 (art. 11); "environment" in 2007; the Nile in 2012. | verified | F[firsts] |
| C6 | Length: 4,432 words in 1923, 13,334 in 2019 (with preamble): about 3 times longer. | verified | F[growth_1923_2019] |
| C7 | 1923 art. 33: "الملك هو رئيس الدولة الأعلى وذاته مصونة لا تمس" (The King is the supreme head of state; his person is inviolable). | verified | D c1923 |

## D. The term limit (the sharpest single-word story)

| # | Fact | Tag | Source |
|---|---|---|---|
| D1 | 1956 (art. 122) and 1964 (art. 103): 6-year term; no limit on re-election found. | verified (project probe) | F[presidential_term] |
| D2 | 1971 art. 77: "مدة الرئاسة ست سنوات ميلادية … ويجوز إعادة انتخاب رئيس الجمهورية **لمدة تالية ومتصلة**" (may be re-elected for one further, consecutive term). | verified (scan): Gazette no. 36 bis (a), 12 Sept 1971, p. 7 | D c1971, `sources/umn/EG-CON.1971.pdf` p. 7 |
| D3 | 1980 art. 77: the same sentence ends "**لمدد أخرى**" (for further terms): the limit is gone. The rest of the sentence is unchanged. | verified (Wikisource 2007 consolidation; the 1980 amendment text itself is transcribed) | D c1980 |
| D4 | That wording then stood through the 2005 and 2007 amendments until 2011. | verified | D c2005, c2007 |
| D5 | 2012 art. 133: 4 years, "ولا يجوز إعادة انتخابه إلا لمرة واحدة" (re-election once only). | verified | D c2012 |
| D6 | 2014 art. 140: 4 years, re-election once only (same words as 2012). | verified | D c2014 |
| D7 | 2014 art. 226 (last paragraph): the texts on re-electing the President may not be amended "ما لم يكن التعديل متعلقاً بالمزيد من الضمانات" (unless the amendment brings more guarantees). | verified | D c2014 art. 226 |
| D8 | 2019 art. 140: 6 years, "ولا يجوز أن يتولى لأكثر من مدتين رئاسيتين متتاليتين" (no more than two consecutive terms). | verified | D c2019 |
| D9 | 2019 art. 241 bis (transitional): the current President's term ends six years from his 2018 election, and he may be re-elected once more. | verified (the Wikisource text has a typo, "المهورية") | D c2019, F[data_anomalies] |

Neutrality: state D7 and D8-D9 side by side, without comment on whether 2019 complied with 226.
The film can let the viewer read both. No claims about who wanted which change.

## E. Article 2: religion, language, sharia

| # | Fact | Tag | Source |
|---|---|---|---|
| E1 | 1923 art. 149, in "General provisions" near the end: "الإسلام دين الدولة واللغة العربية لغتها الرسمية" (Islam is the religion of the State, Arabic its official language). No sharia clause. | verified | D c1923 |
| E2 | The sentence moves: art. 149 (1923) → 138 (1930) → 3 (1956) → absent (1958) → 5 (1964) → 2 (1971 onward). | verified | F[islam_article_migration] |
| E3 | 1971 art. 2 adds "ومبادئ الشريعة الإسلامية **مصدر رئيسي** للتشريع" (a principal source of legislation). | verified (scan): Gazette 12 Sept 1971, p. 2 | D c1971 |
| E4 | 1980 changes it to "**المصدر الرئيسي**" (the principal source): one letter-pair, "ال", and the indefinite becomes definite. | verified | D c1980 |
| E5 | 2014 art. 2 keeps the 1980 wording. | verified | D c2014, F[closest_1923_sentence_in_2019] |

## F. Inheritance between constitutions

| # | Fact | Tag | Source |
|---|---|---|---|
| F1 | 1930 copies 1923 heavily: 118 of its 156 articles are near-verbatim (≥ 0.8 similarity). | verified | F[lineage_adjacent] |
| F2 | 1956 starts almost fresh: 7 near-verbatim of 196. | verified | F[lineage_adjacent] |
| F3 | 2014 inherits 58 near-verbatim articles from 2012 and 15 from 1971-as-amended-2007. | verified | F[lineage_adjacent] |
| F4 | Of 244 sentences in 1923, 132 survive in 1930, 10 in 1956, and 0 in 2014. | verified | F[survival_1923] |
| F5 | Closest 1923 sentence in 2019: "لا يجوز الجمع بين عضوية مجلس الشيوخ ومجلس النواب" (1923 art. 92 → 2019 art. 252), back with the Senate in 2019. | verified | F[closest_1923_sentence_in_2019] |

## G. Where the words come from (see `origins.md` for sources)

| # | Fact | Tag |
|---|---|---|
| G1 | 1923 art. 23, "جميع السلطات مصدرها الأمة واستعمالها يكون على الوجه المبين بهذا الدستور", renders Belgium 1831 art. 25, « Tous les pouvoirs émanent de la Nation. Ils sont exercés de la manière établie par la Constitution. », sentence for sentence. | verified (both texts read) |
| G2 | 1923 art. 24 (King + Senate + Chamber share legislative power) matches Belgium art. 26. | verified |
| G3 | 1923 art. 149 (state religion) has no Belgian source: Belgium had none. | verified |
| G4 | The 1923 text diverges from Belgium on royal power (veto, decree-laws in recess, appointed senators). | verified (secondary) |
| G5 | Egypt's first modern codes (Mixed Courts, 1875-76) were drafted by a French lawyer, Jacques Maunoury, on the Napoleonic model, leaving family law to the sharia courts. Courts' languages: Arabic, Italian, French. | verified |
| G6 | 1883 National Codes: French base, with Italian and Belgian input (Moriondo on the committee). | verified |
| G7 | 1948 Civil Code (Sanhuri), art. 1(2): with no legislative text, the judge rules by custom, then principles of Islamic sharia, then natural law and justice. | verified |
| G8 | Council of State, Law 112/1946, modelled on the French Conseil d'État. | verified |
| G9 | 2007 amendment of art. 74 (emergency powers) adds three features found in France's 1958 art. 16: "grave and immediate" danger (خطر حال وجسيم), consulting the Prime Minister and the heads of both houses, and no dissolution of the houses meanwhile. The 1971 original had none of them. Call it an echo; no source documents a borrowing. | verified (texts: D c1971 vs c2007; French art. 16 in O) |
| G10 | The Supreme Constitutional Court (1979) has no documented foreign model in the sources found. | don't claim a model |

## H. One Belgian sentence, ninety years (the sovereignty clause)

| # | Text | Tag | Source |
|---|---|---|---|
| H0 | Belgium 1831 art. 25: « Tous les pouvoirs émanent de la Nation. Ils sont exercés de la manière établie par la Constitution. » | verified | O |
| H1 | 1923 art. 23 and 1930 art. 23: "جميع السلطات مصدرها **الأمة** واستعمالها يكون على الوجه المبين بهذا الدستور" | verified | D |
| H2 | 1956 art. 2: "السيادة **للأمة**، وتكون ممارستها على الوجه المبين فى هذا الدستور" (sovereignty belongs to the nation) | transcribed | D |
| H3 | 1964 art. 2: "السيادة **للشعب**، وتكون ممارستها على الوجه المبين فى الدستور" (… to the people) | transcribed | D |
| H4 | 1971 art. 3: "السيادة للشعب **وحده**، وهو مصدر السلطات …" (to the people *alone*, and it is the source of powers) | verified (scan p. 2) | D |
| H5 | 2012 art. 5 and 2014 art. 4 keep "السيادة للشعب" and "مصدر السلطات"; 2014 restores "وحده". Every version ends on the Belgian tail, "على الوجه/النحو المبين في الدستور" (in the manner the constitution sets out). | verified | D |

So the sentence's *shape* came from Belgium in 1923 and never left; its *subject* moved from
"the nation" (الأمة) to "the people" (الشعب, 1964) to "the people alone" (1971). Don't explain
why each word was chosen unless a source says so; the change itself is the fact.

Note on G9: `origins.md` compared France's art. 16 with a French translation of the Egyptian art.
74 and dated it 1971. The Arabic texts show the shared features arrive in **2007**.

## Don't say (summary)

- 1923 made sharia a source of law (E1).
- Art. 74 was copied from France (G9: echo only).
- The Supreme Constitutional Court was modelled on any foreign court (G10).
- Ottoman 1876 as a model of 1923; the Mecelle; Italian 1930 penal code (unverified).
- "Egyptian law is French law" without qualification: family law, the sharia tier in 1948, Belgian
  and Italian inputs.
- Who benefited from any change, or why it was made, unless a cited source says so.
