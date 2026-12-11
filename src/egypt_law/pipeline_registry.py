"""Pipeline registry.

kedro run --pipeline ocr   slow: OCR the scanned PDFs into data/ocr/ (committed)
kedro run                  parse every source and build the version history
                           in data/history/ (see README: Rebuilding), and the
                           numbers for the story views in data/stories.json
"""

from kedro.pipeline import Pipeline

from egypt_law.pipelines import history, ocr, parse, stories


def register_pipelines() -> dict[str, Pipeline]:
    build = parse.create_pipeline() + history.create_pipeline()
    build += stories.create_pipeline()
    return {
        "ocr": ocr.create_pipeline(),
        "parse": parse.create_pipeline(),
        "history": build,
        "stories": stories.create_pipeline(),
        "__default__": build,
    }
