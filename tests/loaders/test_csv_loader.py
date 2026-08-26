import pytest
import csv

from contextlib import nullcontext as does_not_raise

from src.core.errors import CSVErrors


class TestCSVLoader:
    @pytest.mark.parametrize(
        argnames=["content", "expectation", "expected_result"],
        argvalues=[
            (
                "",
                does_not_raise(),
                [],
            ),
            (
                "word,translation\nword,слово\n",
                does_not_raise(),
                [{"word": "word", "translation": "слово"}],
            ),
            (
                "word\nblabla\n",
                pytest.raises(
                    ValueError, match=CSVErrors.TRANSLATION_COLUMN_IS_ABSENT_ERROR_MSG
                ),
                None,
            ),
            (
                "translation\nперевод",
                pytest.raises(ValueError, match=CSVErrors.WORD_COLUMN_IS_ABSENT_ERROR_MSG),
                None,
            ),
            (
                "word,translation\nword,\n",
                pytest.raises(ValueError, match=CSVErrors.NONE_TRANSLATION_VALUE_ERROR_MSG),
                None,
            ),
            (
                "word,translation\n,слово\n",
                pytest.raises(ValueError, match=CSVErrors.NONE_WORD_VALUE_ERROR_MSG),
                None,
            ),
            (
                "word,translation\nword,слово\ntranslation,перевод",
                does_not_raise(),
                [
                    {"word": "word", "translation": "слово"},
                    {"word": "translation", "translation": "перевод"},
                ],
            ),
        ],
    )
    def test_import_from(self, content: str, expectation, expected_result, csv_loader):
        bytes_content = content.encode()

        with expectation:
            result = csv_loader.import_from(bytes_content)

            assert result == expected_result

    @pytest.mark.parametrize(
        argnames=["data", "name"],
        argvalues=[
            ([], "vocab"),
            (
                [
                    {"word": "translation", "translation": "перевод"},
                ],
                "vocab",
            ),
            (
                [
                    {"word": "translation", "translation": "перевод"},
                    {"word": "word", "translation": "слово"},
                ],
                "vocab",
            ),
        ],
    )
    def test_export_to(self, data, name, csv_loader, tmp_path):
        path = tmp_path / f"{name}.csv"
        csv_loader.export_to(data, path)

        written_data = []
        with open(path, "r", encoding="utf-8") as csvfile:
            reader = csv.DictReader(csvfile, fieldnames=["word", "translation"])
            for row in reader:
                written_data.append(row)

        assert written_data == data
