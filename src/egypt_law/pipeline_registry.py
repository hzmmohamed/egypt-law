"""Pipeline registry.

kedro run --pipeline ocr   slow: OCR the scanned PDFs into data/ocr/ (committed)
kedro run                  parse every source and build the version history
                           in data/history/ (see README: Rebuilding)
"""

from kedro.pipeline import Pipeline

from egypt_law.pipelines import history, ocr, parse


def register_pipelines() -> dict[str, Pipeline]:
    build = parse.create_pipeline() + history.create_pipeline()
    return {
        "ocr": ocr.create_pipeline(),
        "parse": parse.create_pipeline(),
        "history": build,
        "__default__": build,
    }
