import pytest
import re
import os
import shutil
import uuid
import io

from pathlib import Path
from contextlib import nullcontext as does_not_raise

from fastapi import UploadFile

from src.core.settings import settings
from src.core.exceptions import NotFoundError, InvalidFileFormat
from src.core.errors import FileErrors, VocabularyErrors
from src.core.constants import SUPPORTED_FILE_FORMATS_STRING


class TestVocabularyService:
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

    @pytest.mark.parametrize(
        argnames=["curr_path", "name", "file_format", "expected_result"],
        argvalues=[
            (Path("vocabs"), "vocabulary", "json", Path("vocabs/vocabulary.json")),
        ],
    )
    def test_get_path(
        self,
        curr_path,
        name,
        file_format,
        expected_result,
        vocabulary_service,
    ):
        """
        Проверяет, что метод get_path сервиса VocabularyService корректно формирует путь
        к файлу экспорта на основе переданных параметров.

        Параметризованный тест:
            - curr_path = Path("vocabs"), name = "vocabulary", file_format = "json".
              Ожидается путь Path("vocabs/vocabulary.json").

        Предусловия:
            - Фикстура vocabulary_service предоставляет экземпляр сервиса.

        Действие:
            - Вызывается vocabulary_service.get_path(curr_path, name, file_format).

        Ожидаемый результат:
            - Возвращается объект Path, соответствующий ожидаемому пути.
        """
        result = vocabulary_service.get_path(curr_path, name, file_format)
        assert result == expected_result

    @pytest.mark.parametrize(
        argnames=[
            "vocabulary_id",
            "file_format",
            "expectation",
            "expected_result",
        ],
        argvalues=[
            (
                999,
                "json",
                pytest.raises(
                    NotFoundError, match=VocabularyErrors.NOT_FOUND_ERROR_MSG.format(999)
                ),
                None,
            ),
            (
                1,
                "md",
                pytest.raises(
                    InvalidFileFormat,
                    match=re.escape(
                        FileErrors.INVALID_FILE_FORMAT_ERROR_MSG.format(
                            "md", SUPPORTED_FILE_FORMATS_STRING
                        )
                    ),
                ),
                None,
            ),
            (
                1,
                "json",
                does_not_raise(),
                {
                    "message": "Экспорт успешно выполнен",
                    "file_path": "vocab.json",
                },
            ),
            (
                1,
                "csv",
                does_not_raise(),
                {
                    "message": "Экспорт успешно выполнен",
                    "file_path": "vocab.csv",
                },
            ),
        ],
    )
    def test_export_vocabulary(
        self,
        vocabulary_id,
        file_format,
        expectation,
        expected_result,
        vocabulary_service,
        test_vocabulary_with_entries,
        tmp_path_factory,
    ):
        """
        Проверяет, что метод export_vocabulary сервиса VocabularyService корректно
        обрабатывает различные сценарии экспорта словаря в файл.

        Параметризованный тест охватывает:
            1. Экспорт несуществующего словаря (vocabulary_id=999) –
               ожидается NotFoundError с сообщением об отсутствии словаря.
            2. Экспорт в неподдерживаемом формате ("md") –
               ожидается InvalidFileFormat с сообщением о неподдерживаемом формате.
            3. Успешный экспорт в JSON (формат "json") – ожидается возврат True.
            4. Успешный экспорт в CSV (формат "csv") – ожидается возврат True.

        Предусловия:
            - В базе данных существует словарь с vocabulary_id=1
              (фикстура test_vocabulary_with_entries).
            - Словаря с vocabulary_id=999 не существует.
            - Для случаев с файлом создаётся временный файл в тестовой директории
              (tmp_path_factory).
            - Для остальных случаев создаётся временная директория.

        Действие:
            - В зависимости от параметра should_be_file:
                - Если True – создаётся файл, и его путь передаётся как folder.
                - Если False – создаётся временная папка, и её путь передаётся.
            - Вызывается vocabulary_service.export_vocabulary(vocabulary_id, path_to_pass, file_format).

        Ожидаемый результат:
            - Для ошибок (NotFoundError, InvalidFileFormat) –
              выбрасывается соответствующее исключение с ожидаемым сообщением.
            - Для успешных случаев (форматы json и csv) – возвращается True.
        """
        with expectation:
            os.makedirs(settings.EXPORT_DIR, exist_ok=True)

            result = vocabulary_service.export_vocabulary(vocabulary_id, file_format)
            assert result == expected_result

            shutil.rmtree(settings.EXPORT_DIR)

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        argnames=["data", "filename", "expectation", "expected_result"],
        argvalues=[
            (
                '[{"word": "word", "translation": "translation"}]',
                "voc.json",
                does_not_raise(),
                {
                    "vocabulary": {
                        "name": "voc",
                        "vocabulary_id": 1,
                    },
                    "report": {
                        "imported": 1,
                        "skipped": 0,
                        "errors": [],
                    },
                },
            ),
            (
                "word,translation\nword,translation",
                "voc.csv",
                does_not_raise(),
                {
                    "vocabulary": {
                        "vocabulary_id": 1,
                        "name": "voc",
                    },
                    "report": {
                        "imported": 1,
                        "skipped": 0,
                        "errors": [],
                    },
                },
            ),
            (
                '[{"word": "word", "translation": "translation"}]',
                "voc.md",
                pytest.raises(
                    InvalidFileFormat,
                    match=re.escape(
                        FileErrors.INVALID_FILE_FORMAT_ERROR_MSG.format(
                            "md", SUPPORTED_FILE_FORMATS_STRING
                        )
                    ),
                ),
                None,
            ),
        ],
    )
    async def test_load_vocabulary(
        self, data: str, filename: str, expectation, expected_result, vocabulary_service
    ):
        """
        Проверяет, что метод load_vocabulary сервиса VocabularyService корректно
        загружает данные из файла (JSON или CSV) и создаёт словарь с отчётом об импорте.

        Параметризованный тест охватывает:
            1. Загрузка из JSON-файла с валидным массивом пар слово-перевод –
               ожидается HTTP 201 Created (успешное создание словаря и импорт 1 записи).
            2. Загрузка из CSV-файла с заголовками "word, translation" –
               ожидается успешное создание словаря и импорт 1 записи.
            3. Попытка загрузки из файла с неподдерживаемым расширением (".md") –
               ожидается InvalidFileFormat с сообщением о неподдерживаемом формате.

        Предусловия:
            - Фикстура vocabulary_service предоставляет экземпляр сервиса.
            - Данные для файла передаются как строка (data).
            - Имя файла (filename) определяет ожидаемый формат.

        Действие:
            - Создаётся объект BytesIO с содержимым data, закодированным в UTF-8.
            - Создаётся объект UploadFile с этим содержимым и именем filename.
            - Вызывается vocabulary_service.load_vocabulary(file).

        Ожидаемый результат:
            - Для JSON и CSV: возвращается словарь с ключами "vocabulary" и "report",
              содержащий ожидаемые значения (vocabulary_id=1, name="voc", imported=1, skipped=0).
            - Для неподдерживаемого формата: выбрасывается InvalidFileFormat
              с соответствующим сообщением.
        """
        file_content = io.BytesIO(data.encode())
        file = UploadFile(file=file_content, filename=filename)

        with expectation:
            result = await vocabulary_service.load_vocabulary(file)

            assert result == expected_result

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        argnames=[
            "vocabulary_id",
            "data",
            "filename",
            "expectation",
            "expected_result",
        ],
        argvalues=[
            (
                1,
                "data",
                "data.md",
                pytest.raises(
                    InvalidFileFormat,
                    match=re.escape(
                        FileErrors.INVALID_FILE_FORMAT_ERROR_MSG.format(
                            "md", SUPPORTED_FILE_FORMATS_STRING
                        )
                    ),
                ),
                None,
            ),
            (
                1,
                '[{"word": "word", "translation": "translation"}]',
                "data.json",
                does_not_raise(),
                {
                    "imported": 1,
                    "skipped": 0,
                    "errors": [],
                },
            ),
            (
                1,
                "word,translation\nword,translation",
                "data.csv",
                does_not_raise(),
                {
                    "imported": 1,
                    "skipped": 0,
                    "errors": [],
                },
            ),
            (
                999,
                "word,translation\nword,translation",
                "data.csv",
                pytest.raises(
                    NotFoundError, match=VocabularyErrors.NOT_FOUND_ERROR_MSG.format(999)
                ),
                None,
            ),
        ],
    )
    async def test_import_vocabulary(
        self,
        vocabulary_id,
        data,
        filename,
        expectation,
        expected_result,
        vocabulary_service,
        test_vocabulary_without_entries,
    ):
        """
        Проверяет, что метод import_vocabulary правильно импортирует данный в выбранный по ID словарь

        Параметризованный тест:
            - файл "data.md" импортируется в словарь с id=1 - ожидается исключение InvalidFileFormat
            - файл "data.json" импортируется в словарь с id=1 - ожидается импорт одной пары в словарь
            - файл "data.csv" импортируется в словарь с id=1 - ожидается импорт одной пары в словарь
            - файл "data.csv" импортируется в словарь с id=999 - ожидается исключение NotFoundError

        Предусловия:
            - фикстура vocabulary_service предоставляет экземпляр сервиса
            - фикстура test_vocabulary_without_entries предоставляет экземпляр созданного словаря

        Действие:
            - Вызывается vocabulary_service.import_vocabulary(vocabulary_id, file)

        Ожидаемый результат:
            - Для каждого сценария проверяется, что исключение (если ожидается) выбрасывается.
            - Количество импортированных (imported), пропущенных (skipped) и ошибок (errors) соответствует ожидаемым значениям.
        """
        file_content = io.BytesIO(data.encode())
        file = UploadFile(file=file_content, filename=filename)

        with expectation:
            result = await vocabulary_service.import_vocabulary(vocabulary_id, file)

            assert result == expected_result
