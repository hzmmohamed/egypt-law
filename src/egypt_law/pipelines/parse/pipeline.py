from kedro.pipeline import Pipeline, node

from .check import crosscheck
from .compose import build_documents


def create_pipeline(**kwargs) -> Pipeline:
    return Pipeline(
        [
            node(
                build_documents,
                inputs=["wikisource", "umn_ocr", "transcribed", "params:documents"],
                outputs="documents",
                name="build_documents",
            ),
            node(
                crosscheck,
                inputs=["documents", "params:crosscheck", "params:crosscheck_settings"],
                outputs="crosscheck_report",
                name="crosscheck_against_ocr",
            ),
        ]
    )
