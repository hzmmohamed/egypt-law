"""OCR of the scanned PDFs (UMN Human Rights Library).

None of them has a text layer, so each page is rendered at a fixed DPI and
read by Tesseract (Arabic model). Pages run in parallel; the output is
deterministic for a given Tesseract build and model, both pinned by flake.nix.
A page that does have a text layer is taken as is, without OCR.
"""

import os
import subprocess
from concurrent.futures import ThreadPoolExecutor

import fitz  # PyMuPDF


def _ocr_png(png: bytes, lang: str, psm: int) -> str:
    out = subprocess.run(
        ["tesseract", "stdin", "stdout", "-l", lang, "--psm", str(psm)],
        input=png,
        capture_output=True,
        check=True,
        env={**os.environ, "OMP_THREAD_LIMIT": "1"},
    )
    return out.stdout.decode("utf-8")


def _page_text(page, dpi: int, lang: str, psm: int) -> tuple[str, str]:
    text = page.get_text().strip()
    if text:
        return "text-layer", text
    png = page.get_pixmap(dpi=dpi).tobytes("png")
    return "ocr", _ocr_png(png, lang, psm).strip()


def ocr_scans(scans: dict, params: dict) -> dict:
    """Partitioned PDFs -> partitioned text, one '=== page N (method) ===' block per page."""
    dpi, lang, psm = params["dpi"], params["lang"], params["psm"]
    workers = params.get("workers") or os.cpu_count()
    out = {}
    for name in sorted(scans):
        doc = fitz.open(stream=scans[name](), filetype="pdf")
        pages = list(doc)
        with ThreadPoolExecutor(workers) as pool:
            results = list(pool.map(lambda p: _page_text(p, dpi, lang, psm), pages))
        blocks = [
            f"=== page {i} ({method}) ===\n{text}\n"
            for i, (method, text) in enumerate(results, 1)
        ]
        out[name] = "\n".join(blocks)
    return out
