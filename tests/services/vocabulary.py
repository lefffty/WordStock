import pytest
import uuid

from contextlib import nullcontext as does_not_raise
from tempfile import SpooledTemporaryFile

from fastapi.datastructures import UploadFile, Headers
from fastapi.exceptions import HTTPException


class TestVocabularyService:
    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        argnames=["content", "mime_type", "expectation", "expected_result"],
        argvalues=[
            (
                "",
                "application/txt",
                pytest.raises(HTTPException),
                None,
            ),
            ("", "application/json", pytest.raises(HTTPException), None),
            (
                "text",
                "application/json",
                pytest.raises(HTTPException),
                None,
            ),
            (
                "{ 'word' }",
                "application/json",
                pytest.raises(HTTPException),
                None,
            ),
            (
                '[ {"word": "embedded", "translation": "встроенный"} ]',
                "application/json",
                does_not_raise(),
                [
                    {"word": "embedded", "translation": "встроенный"},
                ],
            ),
        ],
    )
    async def test_parse_json(
        self, content: str, mime_type, expectation, expected_result, vocabulary_service
    ):
        """
        Проверяет, что метод parse_json сервиса VocabularyService корректно обрабатывает
        загрузку и парсинг JSON-файлов с различным содержимым и MIME-типами.

        Параметризованный тест охватывает следующие сценарии:
            - Неверный MIME-тип (application/txt) – ожидается HTTPException.
            - Пустой файл с правильным MIME-типом – ожидается HTTPException.
            - Содержимое не является JSON (строка "text") – ожидается HTTPException.
            - Некорректный синтаксис JSON – ожидается HTTPException.
            - Валидный массив объектов с правильным MIME-типом – ожидается успешный парсинг
              и возврат списка словарей.

        Предусловия:
            - Фикстура vocabulary_service предоставляет экземпляр тестируемого сервиса.
            - Временный файл создаётся с помощью SpooledTemporaryFile.
            - MIME-тип устанавливается через заголовки Headers.

        Действие:
            1. Создаётся временный файл с содержимым content.
            2. Устанавливается MIME-тип через Headers.
            3. Создаётся объект UploadFile.
            4. Вызывается vocabulary_service.parse_json(file).

        Ожидаемый результат:
            - Для невалидных случаев выбрасывается HTTPException.
            - Для валидного случая возвращается список словарей,
              который соответствует expected_result.
        """
        content_bytes = content.encode("utf-8")

        temp_file = SpooledTemporaryFile()
        temp_file.write(content_bytes)
        temp_file.seek(0)

        headers = Headers({"content-Type": mime_type})
        file = UploadFile(file=temp_file, filename="data.json", headers=headers)

        with expectation:
            result = await vocabulary_service.parse_json(file)
            assert result == expected_result

    @pytest.mark.parametrize(
        argnames=["filename", "expected_result"],
        argvalues=[
            ("vvvvocab.json", "vvvvocab"),
            ("", "imported_1234"),
        ],
    )
    def test_get_vocabulary_name(
        self, filename: str, expected_result: str, vocabulary_service, monkeypatch
    ):
        """
        Проверяет, что метод get_vocabulary_name сервиса VocabularyService
        возвращает корректное имя словаря на основе имени файла.

        Параметризованный тест:
            - filename = "vvvvocab.json" – ожидается "vvvvocab" (имя без расширения).
            - filename = "" – ожидается "imported_1234", где "1234" – подменённый UUID.

        Предусловия:
            - Фикстура vocabulary_service предоставляет экземпляр сервиса.
            - Используется monkeypatch для подмены uuid.uuid4,
              чтобы возвращать фиксированное значение "1234".
            - Функция-заглушка uuid4_faker определена внутри теста.

        Действие:
            - Вызывается vocabulary_service.get_vocabulary_name(filename).

        Ожидаемый результат:
            - Возвращается строка, совпадающая с expected_result.
        """
        def uuid4_faker():
            return "1234"

        monkeypatch.setattr(uuid, "uuid4", uuid4_faker)

        result = vocabulary_service.get_vocabulary_name(filename)

        assert result == expected_result
