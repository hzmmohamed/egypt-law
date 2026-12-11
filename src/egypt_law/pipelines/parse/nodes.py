"""Parse each source into the same shape: a document of articles.

    {"preamble": str, "articles": {key: {"crumb": str, "text": str}}, "order": [key]}

key is the article number as a string, with "-bis" for مكرر ("150-bis").
crumb is the article's place in the structure ("الباب الأول › الفصل الثاني").

Two readers: Wikisource wikitext (articles are headings) and OCR text
(articles are short "(مادة N)" lines; Tesseract misreads the Arabic-Indic
numbers, so OCR articles are numbered by their order and the count is checked).
"""

import re
import unicodedata

ORDINALS = {"الأولى": 1, "الاولى": 1, "الأولي": 1}

HEADING = re.compile(r"^(=+)\s*(.*?)\s*=+\s*$")
WS_ARTICLE = re.compile(
    r"^(?:ال)?مادة\s*\(?\s*([0-9]+|الأولى|الاولى|الأولي)\s*\)?\s*(مكرر(?:ة)?)?\s*(?:\(?\s*([أ-ي])\s*\)?)?$"
)
STRUCT = re.compile(r"^(الباب|الفصل|الفرع|القسم)\b")
INLINE_ARTICLE = re.compile(r"^(?:ال)?مادة\s*([0-9]+)\s*[:：]\s*(.*)$")


def clean(s: str) -> str:
    s = re.sub(r"<br\s*/?>", " ", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = s.replace("'''", "").replace("''", "")
    s = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", s)  # [[link|text]] -> text
    s = re.sub(r"\{\{[^{}]*\}\}", "", s)  # templates
    return re.sub(r"[ \t]+", " ", s).strip()


def _key(num, bis, letter=None) -> str:
    n = ORDINALS.get(num) or int(num)
    k = str(n)
    if bis:
        k += "-bis"
    if letter:
        k += "-" + letter
    return k


def _doc():
    return {"preamble": "", "articles": {}, "order": []}


def _add(doc, key, crumb, lines):
    body = "\n".join(lines).strip()
    body = re.sub(r"\n{2,}", "\n", body)
    if key in doc["articles"]:
        raise ValueError(f"duplicate article {key}")
    doc["articles"][key] = {"crumb": crumb, "text": body}
    doc["order"].append(key)


def parse_wikisource(text: str, spec: dict) -> dict:
    """Wikitext -> document.

    spec keys used here:
      start_at:     heading title prefixes where the body starts (that heading included)
      stop_at:      heading title prefixes that end the body
      preamble:     heading title prefix of the preamble, if any
      renumber:     {"<line no>": "<key>"} fixes for mislabelled article headings
      inline_articles: also read "مادة N: text" lines as articles
      preamble_line: a plain line (prefix) that starts the body and the preamble
      drop_lines:   exact lines to drop (PDF extraction artifacts)
      second_is_bis: a repeated article number is the مكرر of the first
    """
    lines = text.splitlines()
    starts = tuple(spec.get("start_at", ()))
    stops = tuple(spec.get("stop_at", ()))
    pre_title = spec.get("preamble")
    renumber = {int(k): v for k, v in (spec.get("renumber") or {}).items()}
    inline = spec.get("inline_articles", False)
    pre_line = spec.get("preamble_line")
    drop = set(spec.get("drop_lines", ()))
    second_is_bis = spec.get("second_is_bis", False)

    doc = _doc()
    crumbs = {}
    cur, buf, pre, in_pre = None, [], [], False
    started = not starts and not pre_line

    def crumb():
        return " › ".join(crumbs[k] for k in sorted(crumbs) if crumbs[k])

    def flush():
        nonlocal cur, buf
        if cur is not None:
            key = cur[0]
            if second_is_bis and key in doc["articles"]:
                key += "-bis"
            _add(doc, key, cur[1], buf)
        cur, buf = None, []

    for no, raw in enumerate(lines, 1):
        line = raw.rstrip()
        if line.strip() in drop:
            continue
        m = HEADING.match(line)
        if m:
            level, title = len(m.group(1)), clean(m.group(2))
            if not started:
                if not title.startswith(starts):
                    continue
                started = True
            if stops and title.startswith(stops):
                flush()
                break
            a = WS_ARTICLE.match(title)
            if a:
                flush()
                in_pre = False
                key = renumber.get(no) or _key(*a.groups())
                cur, buf = (key, crumb()), []
                continue
            flush()
            if pre_title and title.startswith(pre_title):
                in_pre = True
                continue
            in_pre = False
            title = re.sub(r"\s*[-–:]\s*", " ", title, count=1).strip()
            crumbs[level] = title
            for deeper in [k for k in crumbs if k > level]:
                crumbs[deeper] = None
            continue
        if not started:
            if pre_line and line.startswith(pre_line):
                started = in_pre = True
            else:
                continue
        c = clean(line)
        if inline:
            im = INLINE_ARTICLE.match(c)
            if im:
                flush()
                key = renumber.get(no) or _key(im.group(1), None)
                cur, buf = (key, crumb()), [im.group(2)]
                continue
        if in_pre and cur is None:
            pre.append(c)
        elif cur is not None:
            buf.append(c)
    flush()
    doc["preamble"] = re.sub(r"\n{2,}", "\n", "\n".join(pre).strip())
    return doc


# --- OCR ---------------------------------------------------------------------

PAGE = re.compile(r"^=== page (\d+) \((ocr|text-layer)\) ===$")
SENTENCE_END = (".", ":", "؛", "؟", "!", "»")


def _ocr_lines(text: str, pages: list | None):
    page = 0
    for raw in text.splitlines():
        m = PAGE.match(raw)
        if m:
            page = int(m.group(1))
            continue
        if pages and not (pages[0] <= page <= pages[1]):
            continue
        line = unicodedata.normalize("NFC", raw).strip()
        if not line:
            continue
        # page numbers and stray marks
        if re.fullmatch(r"[\W\d٠-٩_]{0,6}", line):
            continue
        yield line


def _paragraphs(lines: list[str]) -> str:
    """OCR gives visual lines; a paragraph ends at a line ending a sentence."""
    out, cur = [], []
    for ln in lines:
        cur.append(ln)
        if ln.endswith(SENTENCE_END):
            out.append(" ".join(cur))
            cur = []
    if cur:
        out.append(" ".join(cur))
    text = "\n".join(re.sub(r"\s+", " ", p).strip() for p in out)
    return re.sub(r"\s+([.،؛:])", r"\1", text)


LETTER = re.compile(r"[\u0621-\u064a]")
HEAD_WORD = re.compile(r"\(?\s*(?:ال)?ماد[ةه]")
STRUCT_HEAD = re.compile(
    r"^(الباب|الفصل|الفرع|القسم)\s+(ال[\u0621-\u064a]+|[0-9٠-٩]+)(?:\s*[-–ـ:]+\s*|\s+)?(.*)$"
)


def is_ocr_heading(line: str) -> bool:
    """'(مادة ٥)' as OCR reads it: the word plus at most a few stray letters
    (Tesseract often reads Arabic-Indic digits as letters)."""
    if len(line) > 24:
        return False
    m = HEAD_WORD.search(line)
    if not m:
        return False
    rest = (line[: m.start()] + line[m.end() :]).replace("مكرر", "")
    return len(LETTER.findall(rest)) <= 3


def parse_ocr(text: str, spec: dict) -> dict:
    """OCR text -> document. Articles are numbered in order of appearance.

    spec keys used here:
      pages:         [first, last] page range holding the constitution body
      expected:      number of articles; a mismatch is an error
      first_article: number of the first article (default 1)
      skip_lines:    regexes of lines to drop (running heads etc.)
      force_heading: regexes of lines that are article headings OCR mangled
    """
    skip = [re.compile(p) for p in spec.get("skip_lines", ())]
    force = [re.compile(p) for p in spec.get("force_heading", ())]
    lines = [
        ln
        for ln in _ocr_lines(text, spec.get("pages"))
        if not any(p.search(ln) for p in skip)
    ]
    doc = _doc()
    levels = ["الباب", "الفصل", "الفرع", "القسم"]
    crumbs = dict.fromkeys(levels)
    n = spec.get("first_article", 1) - 1
    cur, buf, pre = None, [], []
    want_title = None  # structure heading whose title is on the next line

    def crumb():
        return " › ".join(crumbs[k] for k in levels if crumbs[k])

    def flush():
        nonlocal cur, buf
        if cur is not None:
            _add(doc, cur[0], cur[1], [_paragraphs(buf)])
        cur, buf = None, []

    for ln in lines:
        if want_title:
            title_word, want_title = want_title, None
            if not (is_ocr_heading(ln) or STRUCT_HEAD.match(ln)):
                crumbs[title_word] += " " + ln
                continue
        if is_ocr_heading(ln) or any(p.search(ln) for p in force):
            flush()
            bis = "مكرر" in ln
            if not bis:
                n += 1
            cur = (f"{n}-bis" if bis else str(n), crumb())
            continue
        s = STRUCT_HEAD.match(ln)
        if s and len(ln.split()) <= 10 and not ln.endswith(SENTENCE_END[:1]):
            flush()
            word, title = s.group(1), s.group(3).strip()
            crumbs[word] = f"{word} {s.group(2)}" + (f" {title}" if title else "")
            for deeper in levels[levels.index(word) + 1 :]:
                crumbs[deeper] = None
            if not title:
                want_title = word
            continue
        if cur is None:
            pre.append(ln)
        else:
            buf.append(ln)
    flush()
    doc["preamble"] = _paragraphs(pre)
    exp = spec.get("expected")
    got = sum(1 for k in doc["order"] if "-" not in k)
    if exp and got != exp:
        raise ValueError(f"OCR parse found {got} articles, expected {exp}")
    return doc
