import pytest

from src.loaders.csv import CSVLoader
from src.loaders.json import JSONLoader


@pytest.fixture
def csv_loader():
    return CSVLoader()


@pytest.fixture
def json_loader():
    return JSONLoader()
