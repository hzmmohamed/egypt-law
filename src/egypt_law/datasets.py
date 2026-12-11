"""A dataset Kedro doesn't ship: a file as raw bytes (the scanned PDFs)."""

from pathlib import PurePosixPath

import fsspec
from kedro.io import AbstractDataset


class BytesDataset(AbstractDataset):
    def __init__(self, filepath: str):
        self._filepath = PurePosixPath(filepath)

    def load(self) -> bytes:
        with fsspec.open(str(self._filepath), "rb") as f:
            return f.read()

    def save(self, data: bytes) -> None:
        with fsspec.open(str(self._filepath), "wb") as f:
            f.write(data)

    def _describe(self):
        return {"filepath": str(self._filepath)}
