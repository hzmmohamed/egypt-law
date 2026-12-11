"""Build every document named in parameters_documents.yml.

A document is one constitutional text as it stood at one moment:
{"preamble", "articles": {key: {"crumb", "text"}}, "order", "provenance": {key: source}}.

Kinds:
  wikisource   parsed from sources/<file>.wiki
  ocr          parsed from data/ocr/<scan>.txt (Tesseract, not proofread)
  transcribed  articles from data/transcribed/<file>.yml (read off the scan images)
  compose      another document with articles taken from others, dropped,
               appended to, or with structure titles renamed
"""

import re

from .nodes import parse_ocr, parse_wikisource


def sort_key(key: str):
    num, _, rest = key.partition("-")
    return (int(num), rest)


def _expand(keys) -> list[str]:
    out = []
    for k in keys:
        k = str(k)
        m = re.fullmatch(r"(\d+)\.\.(\d+)", k)
        if m:
            out += [str(n) for n in range(int(m.group(1)), int(m.group(2)) + 1)]
        else:
            out.append(k)
    return out


def _normalise(doc: dict, source: str) -> dict:
    doc["order"] = sorted(doc["articles"], key=sort_key)
    doc.setdefault("provenance", {k: source for k in doc["articles"]})
    return doc


def _lines(s) -> str:
    return "\n".join(
        ln.strip() for ln in str(s or "").strip().splitlines() if ln.strip()
    )


def _transcribed(files: list[tuple[str, dict]], field: str = "articles") -> dict:
    """One document from one or more transcription files (in order).

    field: which mapping holds the articles; "replaces" reads an amending
    law's new texts ({key: text}) instead of its own articles.
    """
    arts, prov, pre = {}, {}, []
    for name, data in files:
        if field == "articles":
            pre.append(_lines(data.get("preamble")))
        for k, a in (data.get(field) or {}).items():
            if not isinstance(a, dict):
                a = {"text": a}
            key = re.sub(r"^(\d+)\s*مكرر[اًا]*$", r"\1-bis", str(k).strip())
            if key in arts:
                raise ValueError(f"{name}: article {key} transcribed twice")
            arts[key] = {"crumb": a.get("crumb") or "", "text": _lines(a["text"])}
            prov[key] = f"data/transcribed/{name}.yml (read off the scan)"
    return {
        "preamble": "\n".join(p for p in pre if p),
        "articles": arts,
        "order": list(arts),
        "provenance": prov,
    }


def build_documents(
    wikisource: dict, ocr: dict, transcribed: dict, specs: dict
) -> dict:
    get = builder(wikisource, ocr, transcribed, specs)
    return {name: get(name) for name in specs}


def builder(wikisource: dict, ocr: dict, transcribed: dict, specs: dict):
    """get(name) -> document, building (and caching) what it depends on."""
    built: dict[str, dict] = {}

    def get(name: str) -> dict:
        if name in built:
            return built[name]
        spec = specs[name]
        kind = spec["kind"]
        if kind == "wikisource":
            doc = parse_wikisource(wikisource[spec["file"]](), spec)
            doc = _normalise(doc, f"sources/{spec['file']}.wiki")
        elif kind == "ocr":
            doc = parse_ocr(ocr[spec["scan"]](), spec)
            doc = _normalise(doc, f"data/ocr/{spec['scan']}.txt (OCR)")
        elif kind == "transcribed":
            files = spec.get("files") or [spec["file"]]
            doc = _transcribed(
                [(f, transcribed[f]()) for f in files], spec.get("field", "articles")
            )
            doc = _normalise(doc, "")
        elif kind == "compose":
            doc = _compose(spec, get)
        else:
            raise ValueError(f"{name}: unknown kind {kind}")
        exp = spec.get("expected")
        if exp is not None:
            got = sum(1 for k in doc["articles"] if "-" not in k)
            if got != exp:
                missing = [
                    str(n) for n in range(1, exp + 1) if str(n) not in doc["articles"]
                ]
                raise ValueError(
                    f"{name}: {got} articles, expected {exp}; missing {missing[:20]}"
                )
        built[name] = doc
        return doc

    return get


def _compose(spec: dict, get) -> dict:
    base = get(spec["base"])
    doc = {
        "preamble": base["preamble"],
        "articles": {k: dict(v) for k, v in base["articles"].items()},
        "provenance": dict(base["provenance"]),
    }
    if "preamble_from" in spec:
        doc["preamble"] = get(spec["preamble_from"])["preamble"]
    for take in spec.get("take", []):
        src = get(take["from"])
        keys = _expand(take["keys"]) if "keys" in take else list(src["articles"])
        for k in keys:
            if k not in src["articles"]:
                raise ValueError(f"take: {take['from']} has no article {k}")
            new = dict(src["articles"][k])
            if "crumb_from" in take:
                new["crumb"] = get(take["crumb_from"])["articles"][k]["crumb"]
            elif take.get("keep_crumb", True) and k in doc["articles"]:
                new["crumb"] = doc["articles"][k]["crumb"]
            doc["articles"][k] = new
            doc["provenance"][k] = src["provenance"][k]
    for k in _expand(spec.get("drop", [])):
        doc["articles"].pop(k)
        doc["provenance"].pop(k)
    for k, text in (spec.get("append") or {}).items():
        a = doc["articles"][str(k)]
        a["text"] = a["text"].rstrip() + "\n" + text.strip()
        doc["provenance"][str(k)] += " + " + spec.get("append_source", "appended")
    for k, text in (spec.get("replace") or {}).items():
        doc["articles"][str(k)]["text"] = text.strip()
        doc["provenance"][str(k)] = spec.get("replace_source", "replaced")
    for k, crumb in (spec.get("crumbs") or {}).items():
        doc["articles"][str(k)]["crumb"] = crumb
    for old, new in (spec.get("rename_crumbs") or {}).items():
        for a in doc["articles"].values():
            a["crumb"] = a["crumb"].replace(old, new)
    if spec.get("drop_crumb_below"):
        prefix = spec["drop_crumb_below"]
        for a in doc["articles"].values():
            if a["crumb"].startswith(prefix):
                a["crumb"] = a["crumb"].split(" › ")[0]
    doc["order"] = sorted(doc["articles"], key=sort_key)
    return doc
