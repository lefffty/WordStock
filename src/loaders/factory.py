from .json import JSONLoader
from .csv import CSVLoader
from .base import BaseLoader


def create_loader(format: str) -> BaseLoader | None:
    _mp: dict[str, BaseLoader] = {
        "csv": CSVLoader(),
        "json": JSONLoader(),
    }

    return _mp.get(format, None)
