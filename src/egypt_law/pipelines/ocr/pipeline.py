from kedro.pipeline import Pipeline, node

from .nodes import ocr_scans


def create_pipeline(**kwargs) -> Pipeline:
    return Pipeline(
        [
            node(
                ocr_scans,
                inputs=["umn_scans", "params:ocr"],
                outputs="umn_ocr",
                name="ocr_umn_scans",
            )
        ]
    )
