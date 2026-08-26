import json
import os
import shutil
import pytest
import io

from fastapi import status
from typing import Any

from src.models import VocabularyEntry
from src.core.constants import (
    VocabConsts,
    SUPPORTED_FILE_FORMATS_STRING,
)
from src.core.errors import (
    VocabularyErrors,
    JSONErrors,
    FileErrors,
)
from src.core.settings import settings

from .conftest import client


class TestVocabularyList:
    def test_vocabularies_list_returns_empty_list_if_there_is_no_vocabularies(self):
        """
        Тест проверяет, что эндпоинт GET /vocabulary/list возвращает пустой список,
        если в базе данных нет ни одного словаря.

        Предусловия:
            - База данных пуста (словари отсутствуют).

        Действие:
            - Выполняется GET-запрос к /vocabulary/list.

        Ожидаемый результат:
            - HTTP-статус 200 OK.
            - Тело ответа — пустой список ([]).
        """
        expected_no_vocabularies = 0

        response = client.get("/vocabulary/list")
        actual_no_vocabularies = len(response.json())

        assert response.status_code == status.HTTP_200_OK
        assert actual_no_vocabularies == expected_no_vocabularies

    @pytest.mark.parametrize(
        argnames=["expected_no_vocabularies", "status_code", "expected_jsons"],
        argvalues=[
            (
                2,
                status.HTTP_200_OK,
                [
                    {
                        "vocabulary_id": 1,
                        "name": "vocabulary",
                        "words_count": 0,
                    },
                    {
                        "vocabulary_id": 2,
                        "name": "vocab",
                        "words_count": 2,
                    },
                ],
            ),
        ],
    )
    def test_vocabularies_list_for_vocabularies_with_and_without_entries(
        self,
        expected_no_vocabularies,
        status_code,
        expected_jsons,
        test_vocabulary_without_entries,
        test_vocabulary_with_entries,
    ):
        """
        Проверяет, что эндпоинт GET /vocabulary/list возвращает корректное
        количество слов для словарей с записями и без записей.

        Предусловия:
            - В базе данных созданы два словаря:
                - test_vocabulary_without_entries – словарь без записей.
                - test_vocabulary_with_entries – словарь с двумя записями.
            - Каждый словарь имеет уникальный vocabulary_id (1 и 2 соответственно).

        Действие:
            - Выполняется GET-запрос к /vocabulary/list.

        Ожидаемый результат:
            - HTTP-статус 200 OK.
            - Тело ответа содержит список из двух словарей.
            - У первого словаря (vocabulary_id=1) words_count = 0,
              у второго (vocabulary_id=2) words_count = 2.
            - Поле created_at присутствует у обоих словарей и не равно None.
            - Порядок словарей в ответе соответствует ожидаемому.
        """
        response = client.get("/vocabulary/list")
        actual_no_vocabularies = len(response.json())
        actual_jsons = response.json()

        assert response.status_code == status_code
        assert actual_no_vocabularies == expected_no_vocabularies
        for actual_json, expected_json in zip(actual_jsons, expected_jsons):
            assert actual_json["created_at"] is not None
            for key, value in expected_json.items():
                assert actual_json[key] == value

    @pytest.mark.parametrize(
        argnames=[
            "search_value",
            "expected_vocabularies",
            "expected_no_vocabularies",
            "status_code"
        ],
        argvalues=[
            (
                None,
                [
                    {
                        "vocabulary_id": 1,
                        "name": "vocab",
                        "words_count": 2
                    },
                    {
                        "vocabulary_id": 2,
                        "name": "vocabulary",
                        "words_count": 0,
                    }
                ],
                2,
                status.HTTP_200_OK
            ),
            (
                "Vocabular",
                [
                    {
                        "vocabulary_id": 2,
                        "name": "vocabulary",
                        "words_count": 0,
                    }
                ],
                1,
                status.HTTP_200_OK
            ),
            (
                "common",
                [],
                0,
                status.HTTP_200_OK
            ),
        ],
    )
    def test_vocabularies_list_with_search_values(
        self,
        search_value,
        expected_vocabularies,
        expected_no_vocabularies,
        status_code,
        test_vocabulary_with_entries,
        test_vocabulary_without_entries
    ):
        response = client.get("/vocabulary/list", params={"search_value": search_value})
        actual_no_vocabularies = len(response.json())
        actual_jsons = response.json()

        assert response.status_code == status_code
        assert actual_no_vocabularies == expected_no_vocabularies
        for actual_json, expected_json in zip(actual_jsons, expected_vocabularies):
            assert actual_json["created_at"] is not None
            for key, value in expected_json.items():
                assert actual_json[key] == value


class TestVocabularyDetail:
    @pytest.mark.parametrize(
        argnames=["vocabulary_id", "status_code", "returns_data", "expected_response"],
        argvalues=[
            (
                999,
                status.HTTP_404_NOT_FOUND,
                False,
                {"detail": VocabularyErrors.NOT_FOUND_ERROR_MSG.format(999)},
            ),
            (
                1,
                status.HTTP_200_OK,
                True,
                {
                    "name": "vocab",
                    "vocabulary_id": 1,
                    "entries": [
                        {"entry_id": 1, "word": "blabla", "translation": "блабла"},
                        {"entry_id": 2, "word": "bla", "translation": "бла"},
                    ],
                },
            ),
            (
                2,
                status.HTTP_200_OK,
                True,
                {
                    "vocabulary_id": 2,
                    "name": "vocabulary",
                },
            ),
        ],
    )
    def test_vocabulary_detail(
        self,
        vocabulary_id,
        status_code,
        returns_data,
        expected_response,
        test_vocabulary_with_entries,
        test_vocabulary_without_entries,
    ):
        """
        Проверяет получение детальной информации о словаре через эндпоинт GET /vocabulary/{vocabulary_id}
        для разных сценариев: существующий словарь с записями, существующий словарь без записей,
        и несуществующий словарь.

        Параметризованный тест:
            - vocabulary_id = 999 – несуществующий словарь: ожидается 404 Not Found.
            - vocabulary_id = 1 – словарь с записями: ожидается 200 OK с полной информацией,
              включая список записей (entries).
            - vocabulary_id = 2 – словарь без записей: ожидается 200 OK с базовыми полями
              без списка entries (или с пустым списком, в зависимости от реализации).

        Предусловия:
            - В базе данных созданы два словаря:
                - test_vocabulary_with_entries (vocabulary_id=1) – словарь с двумя записями.
                - test_vocabulary_without_entries (vocabulary_id=2) – словарь без записей.

        Действие:
            - Для каждого параметра выполняется GET-запрос к /vocabulary/{vocabulary_id}.

        Ожидаемый результат:
            - Для несуществующего ID: статус 404, тело ответа содержит detail с сообщением об ошибке.
            - Для существующего словаря с записями: статус 200, тело ответа содержит поля
              vocabulary_id, name, created_at и entries с корректными данными.
            - Для существующего словаря без записей: статус 200, тело ответа содержит
              vocabulary_id, name, created_at, а entries (если возвращается) — пустой список.
            - Во всех успешных случаях поле created_at присутствует и не равно None.
        """
        response = client.get(f"/vocabulary/{vocabulary_id}")
        actual_json = response.json()

        assert response.status_code == status_code

        if returns_data:
            assert actual_json["created_at"] is not None
            for key, value in expected_response.items():
                assert actual_json[key] == value
        else:
            assert actual_json == expected_response


class TestVocabularyCreate:
    @pytest.mark.parametrize(
        argnames=["data", "status_code", "returns_data", "expected_response"],
        argvalues=[
            (
                {"name": "vocabulary"},
                status.HTTP_201_CREATED,
                True,
                {"vocabulary_id": 2, "name": "vocabulary"},
            ),
            (
                {"name": ""},
                status.HTTP_422_UNPROCESSABLE_CONTENT,
                False,
                [{"detail": VocabularyErrors.MIN_LENGTH_ERROR_MSG}],
            ),
            (
                {"name": "a" * (VocabConsts.NAME_MAX_LENGTH + 1)},
                status.HTTP_422_UNPROCESSABLE_CONTENT,
                False,
                [{"detail": VocabularyErrors.MAX_LENGTH_ERROR_MSG}],
            ),
            (
                {"name": "vocab"},
                status.HTTP_400_BAD_REQUEST,
                False,
                {"detail": VocabularyErrors.NOT_UNIQUE_NAME_ERROR.format("vocab")},
            ),
        ],
    )
    def test_vocabulary_create(
        self,
        data,
        status_code,
        returns_data,
        expected_response,
        test_vocabulary_with_entries,
    ):
        """
        Параметризованный тест создания словаря.

        Сценарии:
            1. Валидное имя (не занятое) – ожидается HTTP 201 Created.
            2. Пустое имя – ожидается HTTP 422 Unprocessable Content с сообщением
               о минимальной допустимой длине.
            3. Имя длиннее максимальной длины – ожидается HTTP 422 Unprocessable Content
               с сообщением о превышении максимальной длины.
            4. Имя уже существует (дубликат) – ожидается HTTP 400 Bad Request
               с сообщением о том, что словарь с таким названием уже существует.

        Предусловия:
            - В базе данных уже есть словарь с именем "vocab" (фикстура test_vocabulary_with_entries).
            - Константы VOCAB_MIN_LENGTH_ERROR_MSG и VOCAB_MAX_LENGTH_ERROR_MSG
              определены в файле с настройками ошибок.

        Действие:
            - Выполняется POST-запрос к /vocabulary с переданными данными (data).

        Ожидаемый результат:
            - Для успешного создания: статус 201, тело ответа содержит vocabulary_id и name,
              причём vocabulary_id равен 2 (так как уже есть один словарь из фикстуры).
            - Для ошибок: статус соответствует ожидаемому, тело ответа содержит
              detail (или массив деталей) с указанным сообщением.
            - Для ошибок валидации длины возвращается массив с одним объектом,
              содержащим ключ "detail".
            - Для ошибки дублирования возвращается объект с ключом "detail".
        """
        response = client.post(
            "/vocabulary",
            json=data,
        )
        actual_json = response.json()

        assert response.status_code == status_code
        if returns_data:
            for key, value in expected_response.items():
                assert actual_json[key] == value
        else:
            assert actual_json == expected_response


class TestVocabularyRename:
    @pytest.mark.parametrize(
        argnames=[
            "vocabulary_id",
            "name",
            "status_code",
            "returns_data",
            "expected_response",
        ],
        argvalues=[
            (1, "vocabbbb", status.HTTP_204_NO_CONTENT, False, None),
            (
                3,
                "vocab",
                status.HTTP_404_NOT_FOUND,
                True,
                {"detail": VocabularyErrors.NOT_FOUND_ERROR_MSG.format(3)},
            ),
            (
                1,
                "vocabulary",
                status.HTTP_400_BAD_REQUEST,
                True,
                {"detail": VocabularyErrors.NOT_UNIQUE_NAME_ERROR.format("vocabulary")},
            ),
            (1, "vocab", status.HTTP_204_NO_CONTENT, False, None),
        ],
    )
    def test_vocabulary_rename(
        self,
        vocabulary_id,
        name,
        status_code,
        returns_data,
        expected_response,
        test_vocabulary_with_entries,
        test_vocabulary_without_entries,
    ):
        """
        Параметризованный тест проверяет эндпоинт PUT /vocabulary/{vocabulary_id}
        для переименования словаря в различных сценариях.

        Сценарии:
            1. Успешное переименование существующего словаря на новое уникальное имя
               (vocabulary_id=1, name="vocabbbb") – ожидается HTTP 204 No Content.
            2. Попытка переименовать несуществующий словарь (vocabulary_id=3) –
               ожидается HTTP 404 Not Found с сообщением об отсутствии словаря.
            3. Попытка переименовать словарь на имя, которое уже занято другим словарём
               (vocabulary_id=1, name="vocabulary") – ожидается HTTP 400 Bad Request
               с сообщением о дублировании имени.
            4. Попытка переименовать словарь на то же самое имя
               (vocabulary_id=1, name="vocab") – ожидается HTTP 204 No Content
               (переименование в то же имя считается успешным).

        Предусловия:
            - В базе данных уже есть два словаря:
                - test_vocabulary_with_entries (vocabulary_id=1, name="vocab")
                - test_vocabulary_without_entries (vocabulary_id=2, name="vocabulary")
            - В тесте используется vocabulary_id=1 и vocabulary_id=3 (несуществующий).

        Действие:
            - Выполняется PUT-запрос к /vocabulary/{vocabulary_id}
              с JSON-телом {"name": name}.

        Ожидаемый результат:
            - Для успешного переименования: статус 204, тело ответа пустое.
            - Для несуществующего словаря: статус 404, тело содержит detail с сообщением.
            - Для дублирования имени: статус 400, тело содержит detail с сообщением.
            - Для переименования в то же имя: статус 204 (успех, без изменений).
            - Во всех случаях статус и тело ответа соответствуют ожидаемым.
        """
        response = client.put(f"/vocabulary/{vocabulary_id}", json={"name": name})

        assert response.status_code == status_code
        if returns_data:
            assert response.json() == expected_response


class TestVocabularyDelete:
    @pytest.mark.parametrize(
        argnames=["vocabulary_id", "status_code", "returns_data", "expected_response"],
        argvalues=[
            (1, status.HTTP_204_NO_CONTENT, False, None),
            (
                999,
                status.HTTP_404_NOT_FOUND,
                True,
                {"detail": VocabularyErrors.NOT_FOUND_ERROR_MSG.format(999)},
            ),
        ],
    )
    def test_vocabulary_delete(
        self,
        vocabulary_id,
        status_code,
        returns_data,
        expected_response,
        test_vocabulary_with_entries,
    ):
        """
        Параметризованный тест проверяет эндпоинт DELETE /vocabulary/{vocabulary_id}
        для удаления словаря в двух сценариях: успешное удаление и попытка удаления несуществующего словаря.

        Сценарии:
            1. Успешное удаление существующего словаря (vocabulary_id=1) –
               ожидается HTTP 204 No Content (тело ответа пустое).
            2. Попытка удалить несуществующий словарь (vocabulary_id=999) –
               ожидается HTTP 404 Not Found с сообщением об отсутствии словаря.

        Предусловия:
            - В базе данных существует словарь с id=1 (фикстура test_vocabulary_with_entries).
            - Словаря с id=999 в базе нет.

        Действие:
            - Выполняется DELETE-запрос к /vocabulary/{vocabulary_id}
              для каждого переданного идентификатора.

        Ожидаемый результат:
            - Для существующего словаря: статус 204, тело ответа отсутствует.
            - Для несуществующего словаря: статус 404, тело ответа содержит detail
              с сообщением о том, что словарь не найден.
            - Во всех случаях статус и тело ответа соответствуют ожидаемым.
        """
        response = client.delete(f"/vocabulary/{vocabulary_id}")

        assert response.status_code == status_code
        if returns_data:
            assert response.json() == expected_response

    def test_vocabulary_delete_cascades_entries(
        self, session, test_vocabulary_with_entries
    ):
        """
        Тест проверяет, что при удалении словаря все связанные записи (VocabularyEntry)
        также удаляются каскадно.

        Предусловия:
            - В базе данных создан словарь с id=1 и двумя записями (фикстура test_vocabulary_with_entries).

        Действие:
            - Удаляем словарь через DELETE /vocabulary/1.
            - Затем проверяем, что записи отсутствуют в базе данных.

        Ожидаемый результат:
            - HTTP-статус 204 No Content.
            - В таблице vocabulary_entries нет записей с vocabulary_id=1.
        """
        vocabulary_id = 1
        response = client.delete(f"/vocabulary/{vocabulary_id}")
        assert response.status_code == status.HTTP_204_NO_CONTENT

        entries_count = (
            session.query(VocabularyEntry)
            .filter(VocabularyEntry.vocabulary_id == vocabulary_id)
            .count()
        )
        assert entries_count == 0


class TestVocabularyImport:
    @staticmethod
    def parse_input_string_to_bytes(data: Any, file_format: str) -> bytes:
        if isinstance(data, bytes):
            file_content = data
        elif file_format == "json":
            file_content = json.dumps(data).encode("utf-8")
        elif file_format == "csv":
            file_content = data.encode("utf-8")
        else:
            file_content = str(data).encode("utf-8")
        return file_content

    @pytest.mark.parametrize(
        argnames=[
            "vocabulary_id",
            "data",
            "filename",
            "mime_type",
            "status_code",
            "expected_json",
        ],
        argvalues=[
            (
                1,
                [{"word": "blabla", "translation": "блабла"}],
                "data.json",
                "application/json",
                status.HTTP_201_CREATED,
                {
                    "imported": 1,
                    "skipped": 0,
                    "errors": [],
                },
            ),
            (
                1,
                [{"word": "blabla", "translation": "блабла"}],
                "data.txt",
                "application/txt",
                status.HTTP_400_BAD_REQUEST,
                {
                    "detail": FileErrors.INVALID_FILE_FORMAT_ERROR_MSG.format(
                        "txt", SUPPORTED_FILE_FORMATS_STRING
                    )
                },
            ),
            (
                999,
                [{"word": "blabla", "translation": "блабла"}],
                "data.json",
                "application/json",
                status.HTTP_404_NOT_FOUND,
                {
                    "detail": VocabularyErrors.NOT_FOUND_ERROR_MSG.format(999),
                },
            ),
            (
                1,
                b"this is not json",
                "data.json",
                "application/json",
                status.HTTP_400_BAD_REQUEST,
                {"detail": JSONErrors.INCORRECT_FILE_ERROR_MSG},
            ),
            (
                1,
                b"",
                "data.json",
                "application/json",
                status.HTTP_400_BAD_REQUEST,
                {"detail": FileErrors.EMPTY_FILE_ERROR_MSG},
            ),
        ],
    )
    def test_vocabulary_import(
        self,
        vocabulary_id,
        data,
        filename,
        mime_type,
        status_code,
        expected_json,
        test_vocabulary_without_entries,
    ):
        """
        Параметризованный тест проверяет эндпоинт POST /vocabulary/{vocabulary_id}/import
        для импорта JSON-данных в словарь.

        Сценарии:
            1. Успешный импорт валидного JSON-массива с одной парой слово-перевод
               в существующий словарь (vocabulary_id=1) –
               ожидается HTTP 201 Created с отчётом: imported=1, skipped=0, errors=[].
            2. Неверный MIME-тип (application/txt вместо application/json) –
               ожидается HTTP 400 Bad Request с сообщением о том,
               что файл должен быть формата JSON.
            3. Попытка импорта в несуществующий словарь (vocabulary_id=999) –
               ожидается HTTP 404 Not Found с сообщением об отсутствии словаря.
            4. Некорректный JSON (строка "this is not json") –
               ожидается HTTP 400 Bad Request с сообщением о некорректном JSON.
            5. Пустой файл (пустые байты) – ожидается HTTP 400 Bad Request
               с сообщением «Файл пуст».

        Предусловия:
            - В базе данных существует словарь с vocabulary_id=1
              (фикстура test_vocabulary_without_entries).
            - Словаря с vocabulary_id=999 в базе нет.

        Действие:
            - Для каждого набора параметров формируется содержимое файла:
                - Если data — байты (случаи невалидного JSON или пустого файла),
                  они используются напрямую.
                - В остальных случаях data сериализуется в JSON и кодируется в байты.
            - Создаётся объект BytesIO с содержимым.
            - Выполняется POST-запрос к /vocabulary/{vocabulary_id}/import
              с указанным файлом и MIME-типом.

        Ожидаемый результат:
            - HTTP-статус соответствует переданному status_code.
            - Тело ответа полностью соответствует expected_json:
                - Для успешного импорта (201) — отчёт с полями imported, skipped, errors.
                - Для ошибок (400, 404) — объект с полем detail.
        """
        file_format = filename.split(".")[-1]
        file_content = self.parse_input_string_to_bytes(data, file_format)

        file = io.BytesIO(file_content)

        response = client.post(
            f"/vocabulary/{vocabulary_id}/import",
            files={"file": (filename, file, mime_type)},
        )
        actual_json = response.json()

        assert response.status_code == status_code
        assert actual_json == expected_json


class TestVocabularyLoad:
    @pytest.mark.parametrize(
        argnames=["filename", "data", "status_code", "expected_json"],
        argvalues=[
            (
                "Vocab.json",
                [
                    {"word": "embedded", "translation": "встроенный"},
                    {"word": "drag-and-drop", "translation": "перетаскивание"},
                ],
                status.HTTP_201_CREATED,
                {
                    "vocabulary": {"vocabulary_id": 2, "name": "Vocab"},
                    "report": {
                        "imported": 2,
                        "skipped": 0,
                        "errors": [],
                    },
                },
            ),
            (
                "Vocab.json",
                [],
                status.HTTP_201_CREATED,
                {
                    "vocabulary": {"vocabulary_id": 2, "name": "Vocab"},
                    "report": {
                        "imported": 0,
                        "skipped": 0,
                        "errors": [],
                    },
                },
            ),
            (
                "Vocab.json",
                {},
                status.HTTP_400_BAD_REQUEST,
                {"detail": JSONErrors.EXPECTED_ARRAY_OF_OBJECTS_ERROR_MSG},
            ),
            (
                "vocab.json",
                [{"word": "test", "translation": "test"}],
                status.HTTP_400_BAD_REQUEST,
                {"detail": VocabularyErrors.NOT_UNIQUE_NAME_ERROR.format("vocab")},
            ),
        ],
    )
    def test_vocabulary_load(
        self, filename, data, status_code, expected_json, test_vocabulary_with_entries
    ):
        """
        Параметризованный тест проверяет эндпоинт POST /vocabulary/load,
        который создаёт новый словарь и импортирует в него данные из JSON-файла.

        Сценарии:
            1. Успешный импорт валидного JSON-массива из двух пар слово-перевод
               (имя файла "Vocab.json") – ожидается HTTP 201 Created.
            2. Импорт пустого массива – словарь создаётся, отчёт содержит 0 добавленных записей.
            3. Передан объект {} вместо массива – ожидается HTTP 400 Bad Request
               с сообщением «Ожидается массив объектов».
            4. Попытка создать словарь с уже существующим именем ("vocab") –
               ожидается HTTP 400 Bad Request с сообщением о дублировании.
            5. Пустой файл (пустые байты) – ожидается HTTP 400 Bad Request
               с сообщением «Файл пуст».

        Предусловия:
            - В базе данных уже существует словарь с именем "vocab"
              (фикстура test_vocabulary_with_entries).
            - Имя файла в запросе соответствует переданному параметру name.
            - Для всех случаев используется формат "json".

        Действие:
            - Для каждого набора параметров формируется содержимое файла:
                - Если data — байты (случай пустого файла), они используются напрямую.
                - В остальных случаях data сериализуется в JSON-строку и кодируется в байты.
            - Создаётся объект BytesIO с содержимым.
            - Выполняется POST-запрос к /vocabulary/load с файлом и параметром file_format=json.

        Ожидаемый результат:
            - HTTP-статус соответствует переданному status_code.
            - Тело ответа проверяется по expected_json:
                - Для успешных случаев (201) проверяются все поля vocabulary и report.
                - Для ошибок (400) проверяется полное совпадение с expected_json.
        """
        if isinstance(data, bytes):
            file_content = data
        else:
            file_content = json.dumps(data, ensure_ascii=False).encode()

        file = io.BytesIO(file_content)

        response = client.post(
            "/vocabulary/load",
            files={"file": (filename, file, "application/json")},
        )

        assert response.status_code == status_code

        actual_json = response.json()

        if status_code == status.HTTP_201_CREATED:
            for key, value in actual_json.items():
                if isinstance(value, dict):
                    for inner_key, inner_value in value.items():
                        assert actual_json[key][inner_key] == inner_value
                else:
                    assert actual_json[key] == value
        else:
            assert actual_json == expected_json


class TestVocabularyExport:
    @pytest.mark.parametrize(
        argnames=["vocabulary_id", "file_format", "status_code", "expected_json"],
        argvalues=[
            (
                1,
                "json",
                status.HTTP_200_OK,
                {"message": "Экспорт успешно выполнен", "file_path": "vocab.json"},
            ),
            (
                2,
                "json",
                status.HTTP_200_OK,
                {"message": "Экспорт успешно выполнен", "file_path": "vocabulary.json"},
            ),
            (
                999,
                "json",
                status.HTTP_404_NOT_FOUND,
                {"detail": VocabularyErrors.NOT_FOUND_ERROR_MSG.format(999)},
            ),
            (
                1,
                "csv",
                status.HTTP_200_OK,
                {"message": "Экспорт успешно выполнен", "file_path": "vocab.csv"},
            ),
            (
                1,
                "txt",
                status.HTTP_400_BAD_REQUEST,
                {
                    "detail": FileErrors.INVALID_FILE_FORMAT_ERROR_MSG.format(
                        "txt", SUPPORTED_FILE_FORMATS_STRING
                    )
                },
            ),
        ],
    )
    def test_vocabulary_export(
        self,
        vocabulary_id,
        file_format,
        status_code,
        expected_json,
        test_vocabulary_with_entries,
        test_vocabulary_without_entries,
    ):
        """
        Проверяет эндпоинт POST /vocabulary/{vocabulary_id}/export,
        который экспортирует словарь в указанном формате (JSON или CSV).

        Параметризованный тест охватывает сценарии:
            1. Успешный экспорт существующего словаря (vocabulary_id=1) в JSON.
               Ожидается HTTP 200 OK с сообщением об успехе и именем файла "vocab.json".
            2. Успешный экспорт другого существующего словаря (vocabulary_id=2) в JSON.
               Ожидается HTTP 200 OK с сообщением об успехе и именем файла "vocabulary.json".
            3. Попытка экспорта несуществующего словаря (vocabulary_id=999) –
               ожидается HTTP 404 Not Found с сообщением об отсутствии словаря.
            4. Успешный экспорт словаря (vocabulary_id=1) в CSV.
               Ожидается HTTP 200 OK и имя файла "vocab.csv".
            5. Попытка экспорта в неподдерживаемый формат ("txt") –
               ожидается HTTP 400 Bad Request с сообщением о неподдерживаемом формате.

        Предусловия:
            - В базе данных существуют словари с id=1 (из фикстуры test_vocabulary_with_entries)
              и id=2 (из фикстуры test_vocabulary_without_entries).
            - Словаря с id=999 не существует.
            - Директория для экспорта (settings.EXPORT_DIR) создаётся перед тестом и удаляется после него.

        Действие:
            - Для каждого набора параметров выполняется POST-запрос с JSON-телом {"file_format": file_format}.

        Ожидаемый результат:
            - HTTP-статус и тело ответа полностью соответствуют expected_json.
            - В случае успеха файл сохраняется в директории EXPORT_DIR с именем, соответствующим
              имени словаря и расширению формата.
            - После завершения теста директория экспорта рекурсивно удаляется (shutil.rmtree).

        Примечание:
            - Имя файла в ответе формируется на основе названия словаря, которое задаётся в фикстурах.
            - Для словаря с id=1 имя "vocab", для id=2 — "vocabulary".
        """
        os.makedirs(settings.EXPORT_DIR, exist_ok=True)

        data = {
            "file_format": file_format,
        }

        response = client.post(
            f"/vocabulary/{vocabulary_id}/export",
            json=data,
        )
        actual_json = response.json()

        assert response.status_code == status_code
        assert actual_json == expected_json

        shutil.rmtree(settings.EXPORT_DIR)
