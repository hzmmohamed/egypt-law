"""Pipeline registry.

kedro run --pipeline ocr   slow: OCR the scanned PDFs into data/ocr/ (committed)
kedro run                  parse every source and build the version history
"""

from kedro.pipeline import Pipeline

from egypt_law.pipelines import ocr


def register_pipelines() -> dict[str, Pipeline]:
    return {
        "ocr": ocr.create_pipeline(),
        "__default__": ocr.create_pipeline(),
    }
