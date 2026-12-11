from kedro.pipeline import Pipeline, node

from .nodes import build_history


def create_pipeline(**kwargs) -> Pipeline:
    return Pipeline(
        [
            node(
                build_history,
                inputs=[
                    "documents",
                    "params:timeline",
                    "params:laws_timeline",
                    "params:history",
                ],
                outputs="history_report",
                name="build_history",
            )
        ]
    )
