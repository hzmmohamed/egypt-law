# egypt-law — Egyptian law as a version history

Egyptian law kept as a git history. Each article is one file, and each
change in force is one commit, with the act that made the change as the
commit's author and the day it took effect in its `In-force:` trailer. So
`git log`, `git diff` and `git blame` show what the law said on any date and
which act changed it.

Modelled on [lexifina/moldova-law](https://github.com/lexifina/moldova-law).

## What's in it so far

Every Egyptian constitution from 1923 to today, with their amendments:

| In force | Author (the act) | What changed |
|---|---|---|
| 1923-04-19 | Royal Order 42/1923 | Constitution of 1923: arts. 1-170 |
| 1930-10-22 | Royal Order 70/1930 | Constitution of 1930 replaces it: arts. 1-156 |
| 1934-11-30 | Royal Order 67/1934 | 1930 system ended; no constitution in force |
| 1935-12-12 | Royal Order 118/1935 | Constitution of 1923 restored |
| 1951-10-16 | Law 176/1951 | Amends arts. 159, 160 (Sudan; the King's title) |
| 1952-12-10 | Constitutional declaration | 1923 Constitution falls; no constitution in force |
| 1956-06-23 | Referendum of 23 Jun 1956 | Constitution of 1956: preamble and arts. 1-196 |
| 1958-03-05 | Provisional Constitution of the UAR | arts. 1-73 |
| 1964-03-24 | Constitutional declaration | Provisional Constitution of 1964: arts. 1-169 |
| 1969-01-07 | Constitutional declaration | Adds a provision to art. 94 |
| 1971-09-11 | Referendum of 11 Sep 1971 | Constitution of 1971: arts. 1-193 |
| 1980-05-22 | Referendum of 22 May 1980 | Amends arts. 1, 2, 4, 5, 77; adds Part Seven (arts. 194-211) |
| 2005-05-26 | Referendum of 25 May 2005 | Replaces art. 76; adds 192 bis |
| 2007-03-27 | Referendum of 26 Mar 2007 | Amends 34 articles and the title of Part Five, Chapter Six |
| 2011-02-13 | Constitutional declaration (SCAF) | 1971 Constitution suspended; no constitution in force |
| 2012-12-25 | Referendum of Dec 2012 | Constitution of 2012: preamble and arts. 1-236 |
| 2013-07-03 | Armed Forces statement | 2012 Constitution suspended; no constitution in force |
| 2014-01-18 | Referendum of 14-15 Jan 2014 | Constitution of 2014: preamble and arts. 1-247 |
| 2019-04-23 | Referendum of 20-22 Apr 2019 | Amends arts. 102, 140, 160, 185, 189, 190, 193, 200, 204, 234, 243, 244; adds 150 bis, 241 bis, 244 bis and Part Seven (Senate, arts. 248-254); deletes the chapter titles of Part Six |

And the first law (a pilot, in `laws/107-2013/`):

| In force | Author (the act) | What changed |
|---|---|---|
| 2013-11-25 | Decree-law 107/2013 | Law on public meetings, processions and peaceful demonstrations: preamble and arts. 1-25 |
| 2016-12-16 | Supreme Constitutional Court, case 160/36 | Art. 10 para. 1 unconstitutional, para. 2 falls: art. 10 removed |
| 2017-05-01 | Law 14/2017 | New art. 10 (the urgent-matters judge decides on cancelling or moving a demonstration) |

Its texts were read off Official Gazette page scans from [Manshurat](https://manshurat.org)
(`sources/manshurat/`, OCR in `data/ocr/manshurat/`). Law commits carry a `Law:` trailer
instead of `Constitution:`. Which laws to add next, and from where: `design/laws/feasibility.md`.

The constitutional declarations that governed the gaps (1953, 2011, 2013) are
not in the history yet: in those periods `constitution/` is empty.

Layout: `constitution/preamble.md`, `constitution/art-001.md` … `art-254.md`,
`art-150-bis.md`. Each file has the article heading, its place in the
structure (Part › Chapter › Section) as a quote line, and then the text, one
paragraph per line. A new constitution replaces the whole folder, so
`constitution/art-001.md` is article 1 of whichever constitution was in force.

Each commit's trailers: `In-force:` (the date), `Constitution:` (its year, or
`none`), `Source:` (where the text comes from) and `Source-sha256:` (the saved
files it was built from).

**Dates before 1970.** Git cannot store them: `git commit` refuses them and
`git fsck` rejects hand-made ones. So the commits for 1923-1969 carry
placeholder dates (1 January 1970, one second apart, in order) and the real
date is only in `In-force:`. The tools and the website read `In-force:`.

## Use

```sh
git log -p --word-diff -- constitution/art-140.md   # how article 140 changed
python3 tools/on.py 2016-01-01 140                  # article 140 as it stood on a date
python3 tools/on.py 1975-06-01 77                   # art. 77 of the 1971 Constitution, before 1980
python3 tools/on.py 1925-01-01 1                    # art. 1 of the 1923 Constitution
git log --format='%(trailers:key=In-force,valueonly,separator=) %s' -- constitution/
```

## Website

**Live: https://hzmmohamed.github.io/egypt-law/**. It's rebuilt from the history on
every push to `main` (`.github/workflows/pages.yml`).

`site/index.html` is a single self-contained file, so it opens straight from
disk or from any static host. It has three pages: the reader (the text on any
date, with marks showing what each amendment changed), the changes page, and
search. Rebuild it after the history changes:

```sh
python3 tools/site.py            # writes site/index.html
python3 tools/site.py --offline site/test-build.html   # same page without web fonts, for the test
chromium --headless --allow-file-access-from-files --virtual-time-budget=6000 \
  --dump-dom "file://$PWD/site/test.html" | grep -E 'PASS|FAIL'
```

Design and decisions: `design/reader/` (mockups `reader.html`, `decision.md`).

### Story views (draft)

`site/stories.html` holds five story views: the century strip, the presidential
term as each text states it, words that come and go, borrowing between
constitutions, and the constitution on a given date. **They are AI-generated
drafts that no person has reviewed yet**, and every view says so on screen. Every
number comes from `data/stories.json`, which the Kedro pipeline `stories` computes
from `data/documents.json` and the timelines. The choices that need a human
reading are in `conf/base/parameters_stories.yml`: which article sets the term,
which words are counted and how, and the similarity thresholds.

```sh
nix develop -c kedro run --pipeline stories        # data/stories.json only
python3 tools/stories.py                           # writes site/stories.html
python3 tools/stories.py --offline site/stories-test-build.html
chromium --headless --allow-file-access-from-files --virtual-time-budget=8000 \
  --dump-dom "file://$PWD/site/stories-test.html" | grep -E 'PASS|FAIL'
```

Design and decisions: `design/stories/` (mockups `stories.html`, `decision.md`).

## Rebuilding the history

The history is built by a [Kedro](https://kedro.org) pipeline from the saved
sources, in the Nix dev shell (`flake.nix`: Python, Kedro, PyMuPDF, Tesseract
with the Arabic model):

```sh
nix develop -c kedro run --pipeline ocr   # slow (minutes): OCR the scans into data/ocr/
nix develop -c kedro run                  # parse every source, build data/history/
```

`kedro run` writes:

- `data/documents.json`: every constitutional text as parsed, article by article,
  with where each article's text came from;
- `data/history/`: a fresh repository with one commit per change in force;
- `data/history-report.json`: per commit, the articles amended, added and removed.
  For amendments the build checks these against the article list in the act and
  fails if they differ;
- `data/crosscheck.json`: each text transcribed off a scan, compared article by
  article with an independent OCR reading of the same scan; the articles that
  disagree most are the ones to proofread first.
- `data/stories.json`: the numbers behind the story views (strip, presidency
  rows, word counts, borrowing, date-card topics).

What goes where: `conf/base/parameters_documents.yml` says how each text is
read or composed, `conf/base/parameters_timeline.yml` lists the changes in
force, and `src/egypt_law/` holds the code.

## Sources and limits

- **Arabic Wikisource** (`sources/*.wiki`): the 1923, 1930, 1958, 2012, 2014 texts,
  the 1971 Constitution as amended in 2007, and the 2019 amendments.
  - 2014 is the Committee of Fifty's final draft as put to the referendum, **not the
    Official Gazette text**, with OCR noise (e.g. `الس يدة`, `فهىى`) kept as found.
  - 2019 is an editor's consolidation citing the National Election Authority's proposal;
    only the amended articles are taken from it. Its second "244" is read as 244 bis.
  - 1923: Wikisource heads art. 116 "117"; the build renumbers it. 1930: Wikisource
    lacks arts. 57-79; they come from the scan (below).
  - Wikisource's own "1971" page mixes versions (art. 2 original, art. 76 as of 2005,
    art. 77 as of 1980), so it is not used.
- **University of Minnesota Human Rights Library scans** (`sources/umn/`): page
  images, no text layer. `kedro run --pipeline ocr` reads them with Tesseract into
  `data/ocr/`. Raw OCR drops lines and headings, so it is not used as text directly:
  - **1956 and 1964** (whole texts), **1930 arts. 57-79**, and **the 1971 original
    and the 1980 and 2005 amendments** (the articles that later amendments changed) were
    read off the page images by an AI model (Claude), using the OCR as a draft:
    `data/transcribed/*.yml`. **Not yet checked by a person**; `data/crosscheck.json`
    shows where to look first.
  - The 1971 chain is built backwards from the clean 2007 text: an article no amendment
    touched is the 2007 text in every version; the articles the 1980, 2005 and 2007
    amendments changed come from the scans.
- **In-force dates** are the date the act says it takes effect, or the referendum result
  where it says that. Where that is uncertain the commit says so (`Date:` line):
  the 1923 restoration (Order 118/1935 brings it into force when Parliament meets, 1936),
  Law 176/1951 (in force on Gazette publication), 2005 (promulgation date used).
- **Not yet checked against the Official Gazette (الجريدة الرسمية).** That is the authoritative
  text and the next step.
- Only the constitutions and one pilot law so far (Law 107/2013); the rest of the laws, decrees and rulings are not in yet.

## License

The arrangement, commit messages and tools are CC0 1.0 (see `LICENSE`). As we understand it, the texts
of laws and court rulings are not protected by copyright in Egypt
(Law 82/2002 on Intellectual Property, art. 141). This has not yet been checked against
the text of the law.
