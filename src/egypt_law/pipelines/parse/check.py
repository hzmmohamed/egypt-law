"""Check final texts against an independent OCR parse of the same scan.

OCR numbers articles by order and garbles text, so each article of the final
text is compared with the OCR articles near the same position, and the best
match is kept. Similarity is on letters only (no spaces, digits, punctuation,
or the ى/ي, ة/ه, أ/إ/آ/ا distinctions OCR blurs). A low score points at a
transcription error, a misplaced article, or OCR that dropped lines: those are
the articles to proofread first.
"""

import difflib
import re

FOLD = str.maketrans(
    {"ى": "ي", "ة": "ه", "أ": "ا", "إ": "ا", "آ": "ا", "ؤ": "و", "ئ": "ي"}
)


def letters(s: str) -> str:
    return re.sub(r"[^ء-ي]", "", s).translate(FOLD)


def crosscheck(documents: dict, pairs: list, params: dict) -> dict:
    window = params.get("window", 3)
    flag = params.get("flag_below", 0.9)
    out = {}
    for pair in pairs:
        text, ocr = documents[pair["text"]], documents[pair["ocr"]]
        ocr_keys = ocr["order"]
        ocr_letters = [letters(ocr["articles"][k]["text"]) for k in ocr_keys]
        rows = []
        for i, k in enumerate(text["order"]):
            mine = letters(text["articles"][k]["text"])
            best, best_k = 0.0, None
            for j in range(max(0, i - window), min(len(ocr_keys), i + window + 1)):
                r = difflib.SequenceMatcher(
                    None, mine, ocr_letters[j], autojunk=False
                ).ratio()
                if r > best:
                    best, best_k = r, ocr_keys[j]
            rows.append(
                {"article": k, "similarity": round(best, 3), "ocr_article": best_k}
            )
        sims = [r["similarity"] for r in rows]
        out[pair["text"]] = {
            "against": pair["ocr"],
            "articles": len(rows),
            "median": sorted(sims)[len(sims) // 2] if sims else None,
            "flagged": sorted(
                (r for r in rows if r["similarity"] < flag),
                key=lambda r: r["similarity"],
            ),
        }
    return out
