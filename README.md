# egypt-law — Egyptian law as a version history

Egyptian law kept as a git history. Each article is one file, and each
change in force is one commit **dated the day it took effect**, with the act
that made the change as the commit's author. So `git log`, `git diff` and
`git blame` show what the law said on any date and which act changed it.

Modelled on [lexifina/moldova-law](https://github.com/lexifina/moldova-law).

## What's in it so far

| Commit date | Author (the act) | What changed |
|---|---|---|
| 2014-01-18 | Referendum of 14-15 Jan 2014 | Constitution of 2014: preamble and arts. 1-247 |
| 2019-04-23 | Referendum of 20-22 Apr 2019 | Amends arts. 102, 140, 160, 185, 189, 190, 193, 200, 204, 234, 243, 244; adds 150 bis, 241 bis, 244 bis and Part Seven (Senate, arts. 248-254); deletes the chapter titles of Part Six |

Layout: `constitution/preamble.md`, `constitution/art-001.md` … `art-254.md`,
`art-150-bis.md`. Each file has the article heading, its place in the
structure (Part › Chapter › Section) as a quote line, and then the text, one
paragraph per line.

## Use

```sh
git log -p --word-diff -- constitution/art-140.md   # how the presidential term changed
python3 tools/on.py 2016-01-01 140                  # article 140 as it stood on a date
python3 tools/on.py 2020-01-01 150-bis
git blame constitution/art-102.md                   # which act wrote each paragraph
```

## Website

**Live: https://hzmmohamed.github.io/egypt-law/**. It's rebuilt from the history on
every push to `main` (`.github/workflows/pages.yml`).

`site/index.html` is a single self-contained file, so it opens straight from
disk or from any static host. It has three pages: the reader (the text on any
date, with marks showing what each amendment changed), the amendments page, and
search. Rebuild it after the history changes:

```sh
python3 tools/site.py            # writes site/index.html
python3 tools/site.py --offline site/test-build.html   # same page without web fonts, for the test
chromium --headless --allow-file-access-from-files --virtual-time-budget=6000 \
  --dump-dom "file://$PWD/site/test.html" | grep -E 'PASS|FAIL'
```

Design and decisions: `design/reader/` (mockups `reader.html`, `decision.md`).

## Sources and limits

- **2014 text:** Arabic Wikisource, [دستور جمهورية مصر العربية (2014)](https://ar.wikisource.org/wiki/دستور_جمهورية_مصر_العربية_(2014)).
  This transcribes the Committee of Fifty's final draft, the text put to the referendum.
  It is **not the Official Gazette text**. It has OCR noise (e.g. `الس يدة`, `فهىى`),
  which is kept as found. One stray PDF footnote line after the preamble was dropped.
- **2019 amendments:** Arabic Wikisource, [دستور مصر بعد تعديلات 2019](https://ar.wikisource.org/wiki/دستور_مصر_بعد_تعديلات_2019),
  an editor's consolidated text citing the National Election Authority's published proposal.
  Only the articles the amendment changed or added are taken from it. Its second "244" is
  read as 244 bis. The deletion of Part Six's chapter titles is applied by the build.
  Outside the amended articles, its text is identical to the 2014 text.
- **In-force dates** follow art. 247 (in force when the referendum result is announced):
  18 Jan 2014 and 23 Apr 2019.
- **Not yet checked against the Official Gazette (الجريدة الرسمية).** That is the authoritative
  text and the next step.
- Only the Constitution so far: no laws, decrees or rulings.

The saved sources are in `sources/`, and their sha256 hashes are recorded in each commit's
`Source-sha256:` trailer. To rebuild the history from them:

```sh
python3 -I tools/build.py /tmp/egypt-law-rebuild
```

## License

The arrangement, commit messages and tools are CC0 1.0 (see `LICENSE`). As we understand it, the texts
of laws and court rulings are not protected by copyright in Egypt
(Law 82/2002 on Intellectual Property, art. 141). This has not yet been checked against
the text of the law.
