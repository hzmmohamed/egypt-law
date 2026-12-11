"""Numbers for the story views (design/stories/): data/stories.json.

Every figure site/stories.html shows comes from here, computed from the parsed
texts (documents) and the two timelines; the choices that need a human reading
(which article sets the presidential term, which words to count, similarity
thresholds) are in conf/base/parameters_stories.yml.

Dates that depend on "today" (the length of the text in force now, the share of
the century) are left to the page, so this output stays the same from day to day.
"""

import difflib
import re
from datetime import date

# ---- light Arabic normalisation (same rules as the reader's search)

_DROP = re.compile(r"[ً-ٰٟـ]")  # harakat, superscript alef, tatweel
_MAP = {"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي", "ة": "ه", "ؤ": "و", "ئ": "ي"}
_MAP.update({chr(0x660 + i): str(i) for i in range(10)})
_MAP.update({chr(0x6F0 + i): str(i) for i in range(10)})
WORD = re.compile(r"[ء-ي0-9]+")


def norm_map(s: str) -> tuple[str, list[int]]:
    """Normalised text, and for each of its characters the index in `s`."""
    out, idx = [], []
    for i, ch in enumerate(s):
        if _DROP.match(ch):
            continue
        ch = _MAP.get(ch, ch)
        if ch.isspace():
            if out and out[-1] == " ":
                continue
            ch = " "
        out.append(ch)
        idx.append(i)
    return "".join(out), idx


def norm(s: str) -> str:
    return norm_map(s)[0]


def words(s: str) -> list[str]:
    return WORD.findall(norm(s))


def _days(a: str, b: str) -> int:
    return (date.fromisoformat(b) - date.fromisoformat(a)).days


def _year(d: str) -> int:
    return int(d[:4])


def doc_text(doc: dict) -> str:
    parts = [doc["preamble"]] if doc.get("preamble") else []
    parts += [doc["articles"][k]["text"] for k in doc["order"]]
    return "\n".join(parts)


def _ai(prov: str) -> bool:
    """True where the article was read off a scan image by an AI model."""
    return "read off the scan" in (prov or "")


# ---- the timeline as states in force


def states(timeline: list[dict]) -> list[dict]:
    """One entry per event, with its end (the next event's date; None if current)."""
    out = []
    prev_const = None
    for i, ev in enumerate(timeline):
        end = timeline[i + 1]["date"] if i + 1 < len(timeline) else None
        doc = ev.get("document")
        const = ev.get("constitution") if doc else None
        out.append(
            {
                "date": ev["date"],
                "end": end,
                "days": _days(ev["date"], end) if end else None,
                "document": doc,
                "constitution": const,
                "kind": (
                    "gap" if not doc else "amend" if const == prev_const else "new"
                ),
                "title": ev["title"],
                "act": ev["act"],
                "date_note": ev.get("date_note", ""),
                "provisional": "المؤقت" in ev["title"],
            }
        )
        prev_const = const
    return out


def word_changes(old: dict, new: dict) -> dict:
    """Words removed and added between two texts, article by article."""
    removed = added = changed = 0
    for key in dict.fromkeys(old["order"] + new["order"]):
        a = words(old["articles"][key]["text"]) if key in old["articles"] else []
        b = words(new["articles"][key]["text"]) if key in new["articles"] else []
        if a == b:
            continue
        changed += 1
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(
            None, a, b, autojunk=False
        ).get_opcodes():
            if op in ("delete", "replace"):
                removed += i2 - i1
            if op in ("insert", "replace"):
                added += j2 - j1
    return {"articles": changed, "removed": removed, "added": added}


def strip(sts: list[dict], documents: dict, params: dict) -> dict:
    """The century strip: periods (a constitution's run, or a gap), amendment ticks."""
    periods = []
    for s in sts:
        last = periods[-1] if periods else None
        if s["kind"] == "amend" and last and last["constitution"] == s["constitution"]:
            last["end"], last["texts"] = s["end"], last["texts"] + [s["document"]]
            continue
        periods.append(
            {
                "kind": "gap" if s["kind"] == "gap" else "text",
                "constitution": s["constitution"],
                "start": s["date"],
                "end": s["end"],
                "provisional": s["provisional"],
                "texts": [s["document"]] if s["document"] else [],
                "act": s["act"],
                "title": s["title"],
            }
        )
    shade = 0
    for p in periods:
        p["days"] = _days(p["start"], p["end"]) if p["end"] else None
        if p["kind"] == "text":
            if p["provisional"]:
                p["shade"] = "prov"
            else:
                p["shade"] = "s1" if shade % 2 == 0 else "s2"
                shade += 1
    ticks = []
    prev = None
    for s in sts:
        if s["kind"] == "amend":
            ch = word_changes(documents[prev], documents[s["document"]])
            ticks.append(
                {
                    "date": s["date"],
                    "document": s["document"],
                    "constitution": s["constitution"],
                    "title": s["title"],
                    **ch,
                    "words": ch["removed"] + ch["added"],
                }
            )
        if s["document"]:
            prev = s["document"]
    gaps = [p for p in periods if p["kind"] == "gap"]
    closed_texts = [s for s in sts if s["document"] and s["end"]]
    longest = max(closed_texts, key=lambda s: s["days"])
    closed_periods = [p for p in periods if p["kind"] == "text" and p["end"]]
    shortest = min(closed_periods, key=lambda p: p["days"])
    consts = {p["constitution"] for p in periods if p["kind"] == "text"}
    facts = {
        "first": sts[0]["date"],
        "constitutions": len(consts),
        "provisional": len(
            {p["constitution"] for p in periods if p.get("provisional")}
        ),
        "gaps": len(gaps),
        "gap_days": sum(p["days"] for p in gaps),
        "longest_text": {
            "document": longest["document"],
            "constitution": longest["constitution"],
            "start": longest["date"],
            "end": longest["end"],
            "days": longest["days"],
        },
        "shortest_constitution": {
            "constitution": shortest["constitution"],
            "start": shortest["start"],
            "end": shortest["end"],
            "days": shortest["days"],
        },
    }
    return {
        "periods": periods,
        "ticks": ticks,
        "uncertain": params["uncertain_starts"],
        "facts": facts,
    }


# ---- presidency


def _span(text: str, pattern: str) -> tuple[int, int] | None:
    """Position in the original text of the first match of a normalised pattern."""
    n, idx = norm_map(text)
    m = re.search(pattern, n)
    if not m:
        return None
    return idx[m.start()], idx[m.end() - 1] + 1


def _tokens(text: str) -> list[str]:
    """Whitespace tokens; punctuation-only tokens stick to the word before them."""
    out = []
    for w in text.split():
        if out and not words(w):
            out[-1] += " " + w
        else:
            out.append(w)
    return out


def diff_ops(old: str, new: str) -> list[list]:
    """Word diff of two texts as [[op, text], ...]; op 0 same, -1 removed, 1 added.
    Words are compared in normalised form without punctuation (a stray "،" or
    "." is not a change), and shown as written in the new (or old) text."""
    a, b = _tokens(old), _tokens(new)
    na, nb = [" ".join(words(w)) for w in a], [" ".join(words(w)) for w in b]
    ops = []

    def add(op, ws):
        if not ws:
            return
        if ops and ops[-1][0] == op:
            ops[-1][1] += " " + " ".join(ws)
        else:
            ops.append([op, " ".join(ws)])

    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(
        None, na, nb, autojunk=False
    ).get_opcodes():
        if op == "equal":
            add(0, b[j1:j2])
        else:
            add(-1, a[i1:i2])
            add(1, b[j1:j2])
    return ops


def _first_para(text: str, spans: list) -> tuple[str, bool]:
    """The paragraph(s) up to the last highlighted phrase; whether text was cut."""
    paras = text.split("\n")
    end = max((s[1] for s in spans if s), default=0)
    out, pos = [], 0
    for p in paras:
        out.append(p)
        pos += len(p) + 1
        if pos > end:
            break
    quote = "\n".join(out)
    return quote, len(quote) < len(text.strip())


def presidency(sts: list[dict], documents: dict, params: dict) -> dict:
    pp = params["presidency"]
    rows = []
    for s in sts:
        doc = s["document"]
        if not doc or doc not in pp["articles"]:
            continue
        key = pp["articles"][doc]
        text = documents[doc]["articles"][key]["text"] if key else None
        prev = rows[-1] if rows else None
        if (
            prev
            and prev["constitution"] == s["constitution"]
            and prev["key"] == key
            and prev["full_text"] == text
        ):
            prev["end"] = s["end"]
            prev["documents"].append(doc)
            continue
        row = {
            "start": s["date"],
            "end": s["end"],
            "constitution": s["constitution"],
            "document": doc,
            "documents": [doc],
            "title": s["title"],
            "key": key,
            "full_text": text,
            "ai": bool(key) and _ai(documents[doc]["provenance"].get(key)),
        }
        if key:
            n = norm(text)
            m = re.search(pp["term_pattern"], n)
            row["term_years"] = pp["numbers"][m.group(1)] if m else None
            row["term_word"] = m.group(1) if m else None
            limit = next((l for l in pp["limits"] if l["phrase"] in n), None)
            row["terms"] = limit["terms"] if limit else None
            row["gloss"] = limit["gloss"] if limit else pp["no_limit_gloss"]
            spans = [_span(text, pp["term_pattern"])]
            if limit:
                spans.append(_span(text, re.escape(limit["phrase"])))
            quote, cut = _first_para(text, spans)
            row["quote"], row["cut"] = quote, cut
            row["highlights"] = sorted(s for s in spans if s)
            if prev and prev["constitution"] == s["constitution"] and prev["key"]:
                row["diff"] = diff_ops(prev["quote"], quote)
        else:
            row.update(
                term_years=None,
                terms=None,
                gloss=pp["no_article_gloss"],
                quote=None,
                cut=False,
            )
        row["transitional"] = [
            {
                "key": k,
                "text": documents[doc]["articles"][k]["text"],
                "ai": _ai(documents[doc]["provenance"].get(k)),
            }
            for k in pp.get("transitional", {}).get(doc, [])
        ]
        rows.append(row)
    for r in rows:
        del r["full_text"]
    return {"rows": rows, "monarchy_note": pp["monarchy_note"]}


# ---- words that come and go


def corpus_and_terms(sts: list[dict], documents: dict, params: dict) -> dict:
    docs = list(dict.fromkeys(s["document"] for s in sts if s["document"]))
    texts, index, members = [], {}, {}
    for d in docs:
        doc = documents[d]
        parts = ([doc["preamble"]] if doc.get("preamble") else []) + [
            doc["articles"][k]["text"] for k in doc["order"]
        ]
        ids = []
        for p in parts:
            n = norm(p)
            if n not in index:
                index[n] = len(texts)
                texts.append(n)
            ids.append(index[n])
        members[d] = ids
    nwords = {d: sum(len(WORD.findall(texts[i])) for i in members[d]) for d in docs}
    terms = []
    for t in params["terms"]:
        rx = re.compile(t["pattern"])
        counts = {}
        for d in docs:
            c = sum(len(rx.findall(texts[i])) for i in members[d])
            counts[d] = [c, round(c * 10000 / nwords[d], 1)]
        present = [s for s in sts if s["document"] and counts[s["document"]][0]]
        terms.append(
            {
                **t,
                "counts": counts,
                "first": present[0]["date"] if present else None,
                "last_end": present[-1]["end"] if present else None,
            }
        )
    terms.sort(key=lambda t: t["first"] or "9999")
    return {
        "terms": terms,
        "words": nwords,
        "corpus": {"texts": texts, "docs": members},
    }


# ---- borrowing between constitutions


def _match(new: dict, old: dict, p: dict) -> dict:
    okeys = old["order"]
    owords = {k: [w for w in words(old["articles"][k]["text"])] for k in okeys}
    osets = {k: set(v) for k, v in owords.items()}
    counts = {"near": 0, "adapted": 0, "new": 0}
    pairs = []
    for k in new["order"]:
        text = new["articles"][k]["text"]
        w = words(text)
        s = set(w)
        cands = sorted(
            okeys,
            key=lambda o: -len(s & osets[o]) / (len(s | osets[o]) or 1),
        )[: p["candidates"]]
        best, score = None, 0.0
        for o in cands:
            r = difflib.SequenceMatcher(None, w, owords[o], autojunk=False).ratio()
            if r > score:
                best, score = o, r
        cls = (
            "near"
            if score >= p["near"]
            else "adapted"
            if score >= p["adapted"]
            else "new"
        )
        counts[cls] += 1
        if cls != "new":
            pairs.append(
                [
                    k,
                    best,
                    round(score, 2),
                    diff_ops(old["articles"][best]["text"], text),
                ]
            )
    return {**counts, "n": len(new["order"]), "pairs": pairs}


def lineage(sts: list[dict], documents: dict, params: dict) -> dict:
    p = params["lineage"]
    seen, prev, pairs = set(), None, []
    for s in sts:
        d = s["document"]
        if not d:
            continue
        if s["kind"] == "new" and prev and d not in seen:
            pairs.append((prev, d, False))
        seen.add(d)
        prev = d
    pairs += [(a, b, True) for a, b in p["extra_pairs"]]
    const = {s["document"]: s["constitution"] for s in sts if s["document"]}
    year = {}
    for s in sts:
        if s["document"]:
            year.setdefault(s["document"], _year(s["date"]))
    rows = []
    for old, new, extra in pairs:
        rows.append(
            {
                "old_doc": old,
                "new_doc": new,
                "old_constitution": const[old],
                "new_constitution": const[new],
                "old_year": year[old],
                "new_year": year[new],
                "extra": extra,
                **_match(documents[new], documents[old], p),
            }
        )
    return {
        "near": p["near"],
        "adapted": p["adapted"],
        "candidates": p["candidates"],
        "rows": rows,
    }


# ---- the constitution on a date


def topics(sts: list[dict], documents: dict, params: dict) -> dict:
    docs = list(dict.fromkeys(s["document"] for s in sts if s["document"]))
    out = {}
    for d in docs:
        doc = documents[d]
        out[d] = {}
        for t in params["topics"]:
            if "default" in t:
                key = t["default"]
            elif t.get("from") == "presidency":
                key = params["presidency"]["articles"].get(d)
            else:
                key = t["articles"].get(d)
            if key and key in doc["articles"]:
                out[d][t["id"]] = {
                    "key": key,
                    "text": doc["articles"][key]["text"],
                    "ai": _ai(doc["provenance"].get(key)),
                }
            else:
                out[d][t["id"]] = None
    return {
        "list": [{"id": t["id"], "label": t["label"]} for t in params["topics"]],
        "by_document": out,
    }


def provenance(sts: list[dict], documents: dict) -> dict:
    """Per text in force: words that were read off a scan by an AI model."""
    out = {}
    for d in dict.fromkeys(s["document"] for s in sts if s["document"]):
        doc = documents[d]
        total = ai = 0
        arts = []
        for k in doc["order"]:
            n = len(words(doc["articles"][k]["text"]))
            total += n
            if _ai(doc["provenance"].get(k)):
                ai += n
                arts.append(k)
        out[d] = {"words": total, "ai_words": ai, "ai_articles": len(arts)}
    return out


def build_stories(
    documents: dict, timeline: list, laws_timeline: list, params: dict
) -> dict:
    sts = states(timeline)
    return {
        "about": (
            "Computed by the Kedro pipeline `stories` (src/egypt_law/pipelines/stories) "
            "from data/documents.json, conf/base/parameters_timeline.yml, "
            "parameters_laws.yml and parameters_stories.yml."
        ),
        "states": sts,
        "strip": strip(sts, documents, params),
        "presidency": presidency(sts, documents, params),
        "words": corpus_and_terms(sts, documents, params),
        "lineage": lineage(sts, documents, params),
        "topics": topics(sts, documents, params),
        "provenance": provenance(sts, documents),
        "laws": [
            {
                "date": e["date"],
                "law": e["law"],
                "title": e["title"],
                "act": e["act"],
                "kind": "amend" if e.get("changes") else "new",
            }
            for e in laws_timeline
        ],
    }
