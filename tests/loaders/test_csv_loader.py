import pytest
import csv


class TestCSVLoader:
    @pytest.mark.parametrize(
        argnames=["content", "expected_result"],
        argvalues=[
            ("", []),
            (
                "word,translation\nword,слово\n",
                [{"word": "word", "translation": "слово"}],
            ),
            (
                "word,translation\nword,слово\ntranslation,перевод",
                [
                    {"word": "word", "translation": "слово"},
                    {"word": "translation", "translation": "перевод"},
                ],
            ),
        ],
    )
    def test_import_from(self, content: str, expected_result, csv_loader):
        bytes_content = content.encode()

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
        with open(path, "r") as csvfile:
            reader = csv.DictReader(csvfile, fieldnames=["word", "translation"])
            for row in reader:
                written_data.append(row)

        assert written_data == data
