"""OCR of the scanned PDFs (UMN Human Rights Library).

None of them has a text layer, so each page is rendered at a fixed DPI and
read by Tesseract (Arabic model). Pages run in parallel; the output is
deterministic for a given Tesseract build and model, both pinned by flake.nix.
A page that does have a text layer is taken as is, without OCR.

Settings are per document (parameters_ocr.yml): the book scans (1923-1964)
are high resolution; the Official Gazette facsimiles (1971 onwards) are low
resolution, and the 1971 one is set in two columns, read right then left.
"""

import os
import subprocess
from concurrent.futures import ThreadPoolExecutor

import fitz  # PyMuPDF


def _tesseract(png: bytes, lang: str, psm: int) -> str:
    out = subprocess.run(
        ["tesseract", "stdin", "stdout", "-l", lang, "--psm", str(psm)],
        input=png,
        capture_output=True,
        check=True,
        env={**os.environ, "OMP_THREAD_LIMIT": "1"},
    )
    return out.stdout.decode("utf-8").strip()


def _page_text(page, cfg: dict) -> tuple[str, str]:
    text = page.get_text().strip()
    if text:
        return "text-layer", text
    r = page.rect
    cols = cfg.get("columns", 1)
    width = r.width / cols
    parts = []
    for c in range(cols):  # Arabic: rightmost column first
        x1 = r.width - c * width
        clip = fitz.Rect(x1 - width, 0, x1, r.height)
        pix = page.get_pixmap(dpi=cfg["dpi"], clip=clip, colorspace=fitz.csGRAY)
        parts.append(_tesseract(pix.tobytes("png"), cfg["lang"], cfg["psm"]))
    return "ocr", "\n".join(parts)


def ocr_scans(scans: dict, params: dict) -> dict:
    """Partitioned PDFs -> partitioned text, one '=== page N (method) ===' block per page."""
    workers = params.get("workers") or os.cpu_count()
    out = {}
    for name in sorted(scans):
        cfg = {**params["defaults"], **(params.get("documents") or {}).get(name, {})}
        doc = fitz.open(stream=scans[name](), filetype="pdf")
        with ThreadPoolExecutor(workers) as pool:
            results = list(pool.map(lambda p: _page_text(p, cfg), list(doc)))
        blocks = [
            f"=== page {i} ({method}) ===\n{text}\n"
            for i, (method, text) in enumerate(results, 1)
        ]
        out[name] = "\n".join(blocks)
    return out
