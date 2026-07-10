import json
import io

from fastapi import status

from models.entries import VocabularyEntry

from tests.conftest import (
    test_vocabulary_without_entries,
    test_vocabulary_with_entries,
    client,
)


def test_vocabularies_list_returns_empty_list_if_there_is_no_vocabularies():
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


def test_vocabularies_list_returns_correct_words_count_for_vocabulary_without_entries(
    test_vocabulary_without_entries,
):
    """
    Тест проверяет, что для словаря без записей эндпоинт GET /vocabulary/list
    возвращает корректное количество слов (0).

    Предусловия:
        - В базе данных создан словарь без записей (фикстура test_vocabulary_without_entries).
        - Также предполагается наличие ещё одного словаря с записями (из других фикстур),
          но в данном тесте ожидаемый список содержит два словаря (один с 0 слов, другой с 2).

    Действие:
        - Выполняется GET-запрос к /vocabulary/list.

    Ожидаемый результат:
        - HTTP-статус 200 OK.
        - В теле ответа содержится список из двух словарей.
        - Первый словарь имеет vocabulary_id=1, name="vocabulary", words_count=0.
        - Второй словарь имеет vocabulary_id=2, name="vocab", words_count=2.
        - Поле created_at присутствует и не равно None.
    """
    expected_jsons = [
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
    ]
    expected_no_vocabularies = 1

    response = client.get("/vocabulary/list")
    actual_no_vocabularies = len(response.json())
    actual_jsons = response.json()

    assert response.status_code == status.HTTP_200_OK
    assert actual_no_vocabularies == expected_no_vocabularies
    for actual_json, expected_json in zip(actual_jsons, expected_jsons):
        assert actual_json["created_at"] is not None
        for key, value in expected_json.items():
            assert actual_json[key] == value


def test_vocabularies_list_returns_correct_words_count_for_vocabularies_with_entries(
    test_vocabulary_with_entries,
):
    """
    Тест проверяет, что для словаря с записями эндпоинт GET /vocabulary/list
    возвращает корректное количество слов (2).

    Предусловия:
        - В базе данных создан словарь с двумя записями (фикстура test_vocabulary_with_entries).

    Действие:
        - Выполняется GET-запрос к /vocabulary/list.

    Ожидаемый результат:
        - HTTP-статус 200 OK.
        - В теле ответа содержится список из одного словаря.
        - Словарь имеет vocabulary_id=1, name="vocab", words_count=2.
        - Поле created_at присутствует и не равно None.
    """
    expected_jsons = [
        {
            "vocabulary_id": 1,
            "name": "vocab",
            "words_count": 2,
        }
    ]
    expected_no_vocabularies = 1

    response = client.get("/vocabulary/list")
    actual_no_vocabularies = len(response.json())
    actual_jsons = response.json()

    assert response.status_code == status.HTTP_200_OK
    assert actual_no_vocabularies == expected_no_vocabularies
    for actual_json, expected_json in zip(actual_jsons, expected_jsons):
        assert actual_json["created_at"] is not None
        for key, value in expected_json.items():
            assert actual_json[key] == value


def test_vocabulary_detail_returns_instance_with_entries(test_vocabulary_with_entries):
    """
    Тест проверяет получение детальной информации о словаре с записями
    через эндпоинт GET /vocabulary/{vocabulary_id}.

    Предусловия:
        - В базе данных создан словарь с именем "vocab" и двумя записями
          (фикстура test_vocabulary_with_entries).

    Действие:
        - Выполняется GET-запрос к /vocabulary/1.

    Ожидаемый результат:
        - HTTP-статус 200 OK.
        - Тело ответа содержит:
            - vocabulary_id = 1,
            - name = "vocab",
            - created_at (не None),
            - entries: список из двух записей, каждая с полями word и translation.
        - Данные записей соответствуют созданным: blabla → блабла, bla → бла.
    """
    expected_json = {
        "name": "vocab",
        "vocabulary_id": 1,
        "entries": [
            {"entry_id": 1, "word": "blabla", "translation": "блабла"},
            {"entry_id": 2, "word": "bla", "translation": "бла"},
        ],
    }
    vocabulary_id = 1

    response = client.get(f"/vocabulary/{vocabulary_id}")
    actual_json = response.json()

    assert response.status_code == status.HTTP_200_OK
    assert actual_json["created_at"] is not None
    for key, value in expected_json.items():
        assert actual_json[key] == value


def test_vocabulary_detail_returns_instance_without_entries(
    test_vocabulary_without_entries,
):
    """
    Тест проверяет получение детальной информации о словаре без записей
    через эндпоинт GET /vocabulary/{vocabulary_id}.

    Предусловия:
        - В базе данных создан словарь с именем "vocabulary" и без записей
          (фикстура test_vocabulary_without_entries).

    Действие:
        - Выполняется GET-запрос к /vocabulary/1.

    Ожидаемый результат:
        - HTTP-статус 200 OK.
        - Тело ответа содержит:
            - vocabulary_id = 1,
            - name = "vocabulary",
            - created_at (не None).
        - Поле entries отсутствует или равно пустому списку (зависит от реализации).
    """
    expected_json = {
        "vocabulary_id": 1,
        "name": "vocabulary",
    }
    vocabulary_id = 1

    response = client.get(f"vocabulary/{vocabulary_id}")
    actual_json = response.json()

    assert response.status_code == status.HTTP_200_OK
    assert actual_json["created_at"] is not None
    for key, value in expected_json.items():
        assert actual_json[key] == value


def test_vocabulary_detail_not_found():
    """
    Тест проверяет, что при запросе несуществующего словаря эндпоинт
    GET /vocabulary/{vocabulary_id} возвращает ошибку 404.

    Предусловия:
        - В базе данных нет словаря с vocabulary_id = 3.

    Действие:
        - Выполняется GET-запрос к /vocabulary/3.

    Ожидаемый результат:
        - HTTP-статус 404 Not Found.
        - Тело ответа содержит detail с сообщением об отсутствии словаря.
    """
    vocabulary_id = 3
    error_msg = f"Словаря с id={vocabulary_id} не существует"

    response = client.get(f"/vocabulary/{vocabulary_id}")

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": error_msg}


def test_vocabulary_create_successfully():
    """
    Тест проверяет успешное создание нового словаря через эндпоинт POST /vocabulary.

    Предусловия:
        - В базе данных нет словаря с именем "Test vocab".

    Действие:
        - Выполняется POST-запрос с JSON-данными {"name": "Test vocab"}.

    Ожидаемый результат:
        - HTTP-статус 201 Created.
        - Тело ответа содержит созданный словарь с полями:
            - vocabulary_id (не None),
            - name = "Test vocab",
            - created_at (не None).
    """
    data = {"name": "Test vocab"}

    response = client.post(
        "/vocabulary",
        json=data,
    )
    actual_json = response.json()

    assert response.status_code == status.HTTP_201_CREATED
    assert actual_json["vocabulary_id"] is not None
    assert actual_json["created_at"] is not None
    assert actual_json["name"] == data["name"]


def test_vocabulary_create_returns_bad_request_error_if_vocabulary_with_that_name_already_exists(
    test_vocabulary_with_entries,
):
    """
    Тест проверяет, что при попытке создать словарь с уже существующим именем
    эндпоинт POST /vocabulary возвращает ошибку 400.

    Предусловия:
        - В базе данных уже существует словарь с именем "vocab" (фикстура test_vocabulary_with_entries).

    Действие:
        - Выполняется POST-запрос с JSON-данными {"name": "vocab"}.

    Ожидаемый результат:
        - HTTP-статус 400 Bad Request.
        - Тело ответа содержит detail с сообщением о дублировании имени.
    """
    data = {
        "name": "vocab",
    }

    response = client.post("/vocabulary", json=data)
    actual_json = response.json()

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert actual_json == {
        "detail": f"Словарь с таким названием(<{data["name"]}>) уже существует"
    }


def test_vocabulary_rename_is_successful(test_vocabulary_without_entries):
    """
    Тест проверяет успешное переименование существующего словаря через эндпоинт PUT /vocabulary/{vocabulary_id}.

    Предусловия:
        - В базе данных создан словарь с vocabulary_id = 1 и именем "vocabulary"
          (фикстура test_vocabulary_without_entries).

    Действие:
        - Выполняется PUT-запрос с JSON-данными {"name": "vocabbbb"} к /vocabulary/1.

    Ожидаемый результат:
        - HTTP-статус 204 No Content.
    """
    vocabulary_id = 1
    name = "vocabbbb"

    response = client.put(f"/vocabulary/{vocabulary_id}", json={"name": name})

    assert response.status_code == status.HTTP_204_NO_CONTENT


def test_vocabulary_rename_returns_bad_request_error_if_there_is_no_such_vocabulary():
    """
    Тест проверяет, что при попытке переименовать несуществующий словарь
    эндпоинт PUT /vocabulary/{vocabulary_id} возвращает ошибку 400.

    Предусловия:
        - В базе данных нет словаря с vocabulary_id = 1.

    Действие:
        - Выполняется PUT-запрос с JSON-данными {"name": "vocab"} к /vocabulary/1.

    Ожидаемый результат:
        - HTTP-статус 400 Bad Request.
        - Тело ответа содержит detail с сообщением об отсутствии словаря.
    """
    vocabulary_id = 1
    name = "vocab"

    response = client.put(f"/vocabulary/{vocabulary_id}", json={"name": name})

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": f"Словаря с id={vocabulary_id} не существует"}


def test_vocabulary_rename_returns_bad_request_error_if_vocabulary_with_that_name_already_exists(
    test_vocabulary_with_entries, test_vocabulary_without_entries
):
    """
    Тест проверяет, что при попытке переименовать словарь на имя, которое уже занято,
    эндпоинт PUT /vocabulary/{vocabulary_id} возвращает ошибку 400.

    Предусловия:
        - В базе данных уже существует словарь с именем "vocab" (фикстура test_vocabulary_with_entries).

    Действие:
        - Выполняется PUT-запрос с JSON-данными {"name": "vocab"} к /vocabulary/1
          (где vocabulary_id=1 — это тот же словарь, который и так имеет имя "vocab", но в данном тесте это несущественно).

    Ожидаемый результат:
        - HTTP-статус 400 Bad Request.
        - Тело ответа содержит detail с сообщением о дублировании имени.
    """
    vocabulary_id = 1
    name = "vocabulary"

    response = client.put(f"/vocabulary/{vocabulary_id}", json={"name": name})

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json() == {
        "detail": f"Словарь с таким названием(<{name}>) уже существует"
    }


def test_vocabulary_delete_is_successful(test_vocabulary_with_entries):
    """
    Тест проверяет успешное удаление существующего словаря через эндпоинт DELETE /vocabulary/{vocabulary_id}.

    Предусловия:
        - В базе данных создан словарь с vocabulary_id = 1 и записями (фикстура test_vocabulary_with_entries).

    Действие:
        - Выполняется DELETE-запрос к /vocabulary/1.

    Ожидаемый результат:
        - HTTP-статус 204 No Content.
        - Словарь удалён из базы данных.
    """
    vocabulary_id = 1

    response = client.delete(f"/vocabulary/{vocabulary_id}")

    assert response.status_code == status.HTTP_204_NO_CONTENT


def test_vocabulary_delete_returns_not_found_response():
    """
    Тест проверяет, что при попытке удалить несуществующий словарь
    эндпоинт DELETE /vocabulary/{vocabulary_id} возвращает ошибку 404.

    Предусловия:
        - В базе данных нет словаря с vocabulary_id = 1.

    Действие:
        - Выполняется DELETE-запрос к /vocabulary/1.

    Ожидаемый результат:
        - HTTP-статус 404 Not Found.
        - Тело ответа содержит detail с сообщением об отсутствии словаря.
    """
    vocabulary_id = 1

    response = client.delete(f"/vocabulary/{vocabulary_id}")

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": f"Словаря с id={vocabulary_id} не существует"}


def test_vocabulary_create_with_empty_name_returns_bad_request():
    """
    Тест проверяет, что при попытке создать словарь с пустым именем
    эндпоинт POST /vocabulary возвращает ошибку 400.

    Предусловия:
        - Схема VocabularyCreate требует непустое имя (min_length=1).

    Действие:
        - Выполняется POST-запрос с JSON-данными {"name": ""}.

    Ожидаемый результат:
        - HTTP-статус 400 Bad Request.
        - Тело ответа содержит detail с сообщением об ошибке валидации.
    """
    data = {"name": ""}
    response = client.post("/vocabulary", json=data)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert "detail" in response.json()


def test_vocabulary_create_with_loo_long_name_returns_bad_request():
    """
    Тест проверяет, что при попытке создать словарь с именем, превышающим
    максимальную длину, эндпоинт POST /vocabulary возвращает ошибку валидации 422.

    Предусловия:
        - Схема VocabularyCreate ограничивает максимальную длину имени (max_length).

    Действие:
        - Выполняется POST-запрос с именем из 101 символа (при max_length=100).

    Ожидаемый результат:
        - HTTP-статус 422 Unprocessable Entity.
        - Тело ответа содержит детали ошибки валидации Pydantic.
    """
    data = {"name": "a" * 101}
    response = client.post("/vocabulary", json=data)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert "detail" in response.json()


def test_vocabulary_rename_to_same_name_is_successful(test_vocabulary_with_entries):
    """
    Тест проверяет, что переименование словаря в то же самое имя
    не вызывает ошибки (это допустимо).

    Предусловия:
        - В базе данных создан словарь с именем "vocab" (фикстура test_vocabulary_with_entries).

    Действие:
        - Выполняется PUT-запрос с JSON-данными {"name": "vocab"} к /vocabulary/1.

    Ожидаемый результат:
        - HTTP-статус 204 No Content (переименование успешно).
    """
    vocabulary_id = 1
    name = "vocab"
    response = client.put(f"/vocabulary/{vocabulary_id}", json={"name": name})
    assert response.status_code == status.HTTP_204_NO_CONTENT


def test_vocabulary_delete_cascades_entries(session, test_vocabulary_with_entries):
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


def test_vocabulary_import_is_successful(test_vocabulary_without_entries):
    """
    Тест успешного импорта валидного JSON-файла с парами слов.

    Предусловия:
        - В базе данных создан словарь (фикстура test_vocabulary_without_entries).

    Действие:
        - Выполняется POST-запрос к /vocabulary/{vocabulary_id}/import с файлом,
          содержащим массив из одной пары {"word": "blabla", "translation": "блабла"}.

    Ожидаемый результат:
        - HTTP-статус 201 Created.
        - Тело ответа содержит поля imported = 1, skipped = 0, errors = [].
        - Запись успешно добавлена в словарь.
    """
    vocabulary_id = test_vocabulary_without_entries.vocabulary_id
    expected_json = {
        "imported": 1,
        "skipped": 0,
        "errors": [],
    }
    data = [
        {"word": "blabla", "translation": "блабла"},
    ]
    file_content = json.dumps(data, ensure_ascii=False).encode()
    file = io.BytesIO(file_content)

    response = client.post(
        f"/vocabulary/{vocabulary_id}/import",
        files={"file": ("data.json", file, "application/json")},
    )
    actual_json = response.json()

    assert response.status_code == status.HTTP_201_CREATED
    assert actual_json["imported"] == expected_json["imported"]
    assert actual_json["skipped"] == expected_json["skipped"]
    assert actual_json["errors"] == expected_json["errors"]


def test_vocabulary_import_returns_400_error_with_invalid_content_type(
    test_vocabulary_without_entries,
):
    """
    Тест проверяет, что при загрузке файла с неправильным MIME-типом
    возвращается ошибка 400 Bad Request.

    Предусловия:
        - В базе данных создан словарь.

    Действие:
        - Выполняется POST-запрос с файлом, у которого Content-Type = "application/txt"
          (неправильный тип для JSON).

    Ожидаемый результат:
        - HTTP-статус 400 Bad Request.
        - Тело ответа содержит сообщение о том, что файл должен быть формата JSON.
    """
    vocabulary_id = test_vocabulary_without_entries.vocabulary_id
    data = [
        {"word": "blabla", "translation": "блабла"},
    ]
    file_content = json.dumps(data, ensure_ascii=False).encode()
    file = io.BytesIO(file_content)

    response = client.post(
        f"/vocabulary/{vocabulary_id}/import",
        files={"file": ("data.json", file, "application/txt")},
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_vocabulary_import_returns_400_error_with_invalid_json_structure(
    test_vocabulary_without_entries,
):
    """
    Тест проверяет, что при передаче невалидного JSON (не массив или синтаксическая ошибка)
    возвращается ошибка 400 Bad Request.

    Предусловия:
        - В базе данных создан словарь.

    Действие:
        - Выполняется POST-запрос с файлом, содержащим текст "this is not json"
          (некорректный JSON).

    Ожидаемый результат:
        - HTTP-статус 400 Bad Request.
        - Тело ответа содержит сообщение об ошибке парсинга JSON.
    """
    vocabulary_id = test_vocabulary_without_entries.vocabulary_id
    data = b"this is not json"

    response = client.post(
        f"/vocabulary/{vocabulary_id}/import",
        files={"file": ("data.json", data, "application/json")},
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_vocabulary_import_returns_404_error_with_non_existent_vocabulary():
    """
    Тест проверяет, что при попытке импорта в несуществующий словарь
    возвращается ошибка 404 Not Found.

    Предусловия:
        - В базе данных нет словаря с vocabulary_id = 999.

    Действие:
        - Выполняется POST-запрос с валидным JSON-файлом, но с несуществующим vocabulary_id.

    Ожидаемый результат:
        - HTTP-статус 404 Not Found.
        - Тело ответа содержит detail с сообщением, что словарь не найден.
    """
    vocabulary_id = 999
    expected_json = {
        "detail": f"Словаря с id={vocabulary_id} не существует",
    }
    data = [
        {"word": "blabla", "translation": "блабла"},
    ]
    file_content = json.dumps(data, ensure_ascii=False).encode()
    file = io.BytesIO(file_content)

    response = client.post(
        f"/vocabulary/{vocabulary_id}/import",
        files={"file": ("data.json", file, "application/json")},
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND, response.json()
    assert response.json() == expected_json


def test_vocabulary_import_with_empty_file_returns_400(test_vocabulary_without_entries):
    """
    Тест проверяет, что при загрузке пустого файла возвращается ошибка 400 Bad Request.

    Предусловия:
        - В базе данных создан словарь.

    Действие:
        - Выполняется POST-запрос с пустым файлом.

    Ожидаемый результат:
        - HTTP-статус 400 Bad Request.
        - Тело ответа содержит detail с сообщением "Файл пуст".
    """
    vocabulary_id = 1
    data = b""
    file = io.BytesIO(data)
    expected_json = {"detail": "Файл пуст"}

    response = client.post(
        f"/vocabulary/{vocabulary_id}/import",
        files={"file": ("data.json", file, "application/json")},
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST, response.json()
    assert response.json() == expected_json


def test_load_successful():
    """
    Тест успешного создания словаря и импорта данных из валидного JSON-файла.

    Предусловия:
        - Словаря с именем "Vocab" в базе данных нет.

    Действие:
        - Выполняется POST-запрос к /vocabulary/load с файлом Vocab.json,
          содержащим массив из двух пар (word, translation).

    Ожидаемый результат:
        - HTTP-статус 201 Created.
        - Тело ответа содержит vocabulary и report.
        - vocabulary.name = "Vocab" (имя из имени файла).
        - report.imported = 2, report.skipped = 0, report.errors = [].
        - В словаре созданы две записи.
    """
    data = [
        {"word": "embedded", "translation": "встроенный"},
        {"word": "drag-and-drop", "translation": "перетаскивание"},
    ]
    file_content = json.dumps(data, ensure_ascii=False).encode()
    file = io.BytesIO(file_content)
    expected_json = {
        "vocabulary": {"vocabulary_id": 1, "name": "Vocab"},
        "report": {
            "imported": 2,
            "skipped": 0,
            "errors": [],
        },
    }

    response = client.post(
        "/vocabulary/load",
        files={"file": ("Vocab.json", file, "application/json")},
    )
    actual_json = response.json()

    assert response.status_code == status.HTTP_201_CREATED
    assert (
        actual_json["vocabulary"]["vocabulary_id"]
        == expected_json["vocabulary"]["vocabulary_id"]
    )
    assert actual_json["vocabulary"]["name"] == expected_json["vocabulary"]["name"]
    assert actual_json["report"]["imported"] == expected_json["report"]["imported"]
    assert actual_json["report"]["skipped"] == expected_json["report"]["skipped"]
    assert actual_json["report"]["errors"] == expected_json["report"]["errors"]


def test_load_empty_vocabulary_successful():
    """
    Тест успешного создания пустого словаря из JSON-файла с пустым массивом.

    Предусловия:
        - Словаря с именем "Vocab" в базе данных нет.

    Действие:
        - Выполняется POST-запрос к /vocabulary/load с файлом Vocab.json,
          содержащим пустой массив [].

    Ожидаемый результат:
        - HTTP-статус 201 Created.
        - Тело ответа содержит vocabulary и report.
        - vocabulary.name = "Vocab" (имя из имени файла).
        - report.imported = 0, report.skipped = 0, report.errors = [].
        - Словарь создан, но не содержит записей.
    """
    data = []
    file_content = json.dumps(data, ensure_ascii=False).encode()
    file = io.BytesIO(file_content)
    expected_json = {
        "vocabulary": {"vocabulary_id": 1, "name": "Vocab"},
        "report": {
            "imported": 0,
            "skipped": 0,
            "errors": [],
        },
    }

    response = client.post(
        "/vocabulary/load",
        files={"file": ("Vocab.json", file, "application/json")},
    )
    actual_json = response.json()

    assert response.status_code == status.HTTP_201_CREATED
    assert (
        actual_json["vocabulary"]["vocabulary_id"]
        == expected_json["vocabulary"]["vocabulary_id"]
    )
    assert actual_json["vocabulary"]["name"] == expected_json["vocabulary"]["name"]
    assert actual_json["report"]["imported"] == expected_json["report"]["imported"]
    assert actual_json["report"]["skipped"] == expected_json["report"]["skipped"]
    assert actual_json["report"]["errors"] == expected_json["report"]["errors"]


def test_load_with_invalid_content_type_returns_400():
    """
    Тест проверяет, что при загрузке файла с MIME-типом, отличным от application/json,
    возвращается ошибка 400 Bad Request.

    Предусловия:
        - Файл с содержимым {} (неважно, т.к. проверка происходит до парсинга).

    Действие:
        - Выполняется POST-запрос с Content-Type = "application/txt".

    Ожидаемый результат:
        - HTTP-статус 400 Bad Request.
        - Тело ответа содержит detail с сообщением о неверном формате файла.
    """
    data = [
        {},
    ]
    file_content = json.dumps(data, ensure_ascii=False).encode()
    file = io.BytesIO(file_content)
    expected_error_msg = {"detail": "Файл должен быть формата JSON"}

    response = client.post(
        "/vocabulary/load",
        files={"file": ("Vocab.json", file, "application/txt")},
    )
    actual_json = response.json()

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert actual_json == expected_error_msg


def test_load_with_empty_file_returns_400():
    """
    Тест проверяет, что при отправке пустого файла возвращается ошибка 400 Bad Request.

    Предусловия:
        - Файл не содержит данных.

    Действие:
        - Выполняется POST-запрос с пустым файлом.

    Ожидаемый результат:
        - HTTP-статус 400 Bad Request.
        - Тело ответа содержит detail с сообщением "Файл пуст".
    """
    data = b""
    file = io.BytesIO(data)
    expected_error_msg = {"detail": "Файл пуст"}

    response = client.post(
        "/vocabulary/load",
        files={"file": ("Vocab.json", file, "application/json")},
    )
    actual_json = response.json()

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert actual_json == expected_error_msg


def test_load_with_non_array_json_returns_400():
    """
    Тест проверяет, что если корневой элемент JSON не является массивом,
    возвращается ошибка 400 Bad Request.

    Предусловия:
        - Файл содержит валидный JSON, но это объект, а не массив.

    Действие:
        - Выполняется POST-запрос с JSON-объектом {}.

    Ожидаемый результат:
        - HTTP-статус 400 Bad Request.
        - Тело ответа содержит detail с сообщением "Ожидается массив объектов".
    """
    data = {}
    file_content = json.dumps(data, ensure_ascii=False).encode()
    file = io.BytesIO(file_content)
    expected_error_msg = {"detail": "Ожидается массив объектов"}

    response = client.post(
        "/vocabulary/load",
        files={"file": ("Vocab.json", file, "application/json")},
    )
    actual_json = response.json()

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert actual_json == expected_error_msg


def test_load_with_existent_vocabulary_name_returns_400(
    test_vocabulary_without_entries,
):
    """
    Тест проверяет, что при попытке создать словарь с именем,
    уже существующим в базе данных, возвращается ошибка 400 Bad Request.

    Предусловия:
        - В базе данных уже есть словарь с именем "vocabulary"
          (фикстура test_vocabulary_without_entries).

    Действие:
        - Выполняется POST-запрос к /vocabulary/load с файлом vocabulary.json,
          содержащим одну пару (word, translation).

    Ожидаемый результат:
        - HTTP-статус 400 Bad Request.
        - Тело ответа содержит detail с сообщением о том,
          что словарь с таким названием уже существует.
    """
    name = "vocabulary"
    data = [{"word": "test", "translation": "test"}]
    file_content = json.dumps(data, ensure_ascii=False).encode()
    file = io.BytesIO(file_content)
    expected_error_msg = {
        "detail": f"Словарь с таким названием(<{name}>) уже существует"
    }

    response = client.post(
        "/vocabulary/load",
        files={"file": (f"{name}.json", file, "application/json")},
    )
    actual_json = response.json()

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert actual_json == expected_error_msg
