import pytest
import json

from contextlib import nullcontext as does_not_raise


class TestJSONLoader:
    extension = "json"

    @pytest.mark.parametrize(
        argnames=["content", "expectation", "expected_result"],
        argvalues=[
            (
                "",
                pytest.raises(ValueError, match="Файл пуст"),
                None,
            ),
            (
                "['word':",
                pytest.raises(ValueError, match="Некорректный JSON"),
                None,
            ),
            (
                '{"word": "word"}',
                pytest.raises(ValueError, match="Ожидается массив объектов"),
                None,
            ),
            (
                '["word"]',
                pytest.raises(ValueError, match="Каждый элемент должен быть словарём"),
                None,
            ),
            (
                '[{"word": "word"}]',
                pytest.raises(
                    ValueError,
                    match="Каждый объект должен содержать поля 'word' и 'translation'",
                ),
                None,
            ),
            [
                '[{"word": "word", "translation": "translation"}]',
                does_not_raise(),
                [{"word": "word", "translation": "translation"}],
            ],
        ],
    )
    def test_import_from(self, content, expectation, expected_result, json_loader):
        with expectation:
            bytes_content = content.encode("utf-8")

            result = json_loader.import_from(bytes_content)

            assert result == expected_result

    @pytest.mark.parametrize(
        argnames=["data", "name"],
        argvalues=[
            ([], "vocab"),
            ([{"word": "word", "translation": "слово"}], "vocab"),
            (
                [
                    {"word": "translation", "translation": "перевод"},
                    {"word": "word", "translation": "слово"},
                ],
                "vocab",
            ),
        ],
    )
    def test_export_to(self, data, name, json_loader, tmp_path):
        path = tmp_path / f"{name}.{self.extension}"

        json_loader.export_to(data, path)

        with open(path, "r", encoding="utf-8") as f:
            written_data = json.load(f)

        assert data == written_data
