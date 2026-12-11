from kedro.pipeline import Pipeline, node

from .nodes import build_stories


def create_pipeline(**kwargs) -> Pipeline:
    return Pipeline(
        [
            node(
                build_stories,
                inputs=[
                    "documents",
                    "params:timeline",
                    "params:laws_timeline",
                    "params:stories",
                ],
                outputs="stories",
                name="build_stories",
            )
        ]
    )
