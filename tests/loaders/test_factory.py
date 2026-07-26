import pytest

from src.loaders.factory import create_loader
from src.loaders.json import JSONLoader
from src.loaders.csv import CSVLoader


@pytest.mark.parametrize(
    argnames=["format", "expected_result"],
    argvalues=[
        ("md", None),
        ("json", JSONLoader),
        ("csv", CSVLoader),
    ],
)
def test_create_loader(format, expected_result):
    result = create_loader(format)

    if expected_result is not None:
        assert isinstance(result, expected_result)
    else:
        assert result is None
