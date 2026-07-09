from fastapi import status

from tests.conftest import client, session
from tests.factories.factories import (
    create_word,
    create_translation,
    create_vocabulary,
    create_entry,
)


def _unique_suffix():
    """Генерирует уникальный суффикс для избежания конфликтов уникальности."""
    import time

    return str(int(time.time() * 1000)) + str(id(object()))


def test_entry_create_is_successful(session):
    """
    Тест проверяет успешное создание записи (связи слово-перевод-словарь)
    через эндпоинт POST /entries.

    Предусловия:
        - В базе данных созданы слово, перевод и словарь через фабрики.

    Действие:
        - Выполняется POST-запрос с JSON-данными, содержащими word_id, translation_id, vocabulary_id.

    Ожидаемый результат:
        - HTTP-статус 201 Created.
        - Тело ответа содержит созданную запись с полями entry_id, word_id, translation_id, vocabulary_id.
    """
    word = create_word(session)
    translation = create_translation(session)
    vocabulary = create_vocabulary(session)

    data = {
        "word_id": word.word_id,
        "translation_id": translation.translation_id,
        "vocabulary_id": vocabulary.vocabulary_id,
    }

    response = client.post("/entries", json=data)
    assert response.status_code == status.HTTP_201_CREATED
    actual_json = response.json()
    assert actual_json["entry_id"] is not None
    assert actual_json["word_id"] == data["word_id"]
    assert actual_json["translation_id"] == data["translation_id"]
    assert actual_json["vocabulary_id"] == data["vocabulary_id"]


def test_entry_create_negative_vocabulary_id_returns_422_error(session):
    """
    Тест проверяет, что при попытке создать запись с отрицательным vocabulary_id
    эндпоинт POST /entries возвращает ошибку валидации 422.

    Предусловия:
        - Созданы слово и перевод через фабрики.

    Действие:
        - Выполняется POST-запрос с vocabulary_id = -1.

    Ожидаемый результат:
        - HTTP-статус 422 Unprocessable Entity.
        - Тело ответа содержит детали ошибки валидации Pydantic.
    """
    word = create_word(session)
    translation = create_translation(session)

    data = {
        "word_id": word.word_id,
        "translation_id": translation.translation_id,
        "vocabulary_id": -1,
    }

    response = client.post("/entries", json=data)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert "detail" in response.json()


def test_entry_create_negative_word_id_returns_422_error(session):
    """
    Тест проверяет, что при попытке создать запись с отрицательным word_id
    эндпоинт POST /entries возвращает ошибку валидации 422.

    Предусловия:
        - Созданы перевод и словарь через фабрики.

    Действие:
        - Выполняется POST-запрос с word_id = -1.

    Ожидаемый результат:
        - HTTP-статус 422 Unprocessable Entity.
        - Тело ответа содержит детали ошибки валидации Pydantic.
    """
    translation = create_translation(session)
    vocabulary = create_vocabulary(session)

    data = {
        "word_id": -1,
        "translation_id": translation.translation_id,
        "vocabulary_id": vocabulary.vocabulary_id,
    }

    response = client.post("/entries", json=data)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert "detail" in response.json()


def test_entry_create_negative_translation_id_returns_422_error(session):
    """
    Тест проверяет, что при попытке создать запись с отрицательным translation_id
    эндпоинт POST /entries возвращает ошибку валидации 422.

    Предусловия:
        - Созданы слово и словарь через фабрики.

    Действие:
        - Выполняется POST-запрос с translation_id = -1.

    Ожидаемый результат:
        - HTTP-статус 422 Unprocessable Entity.
        - Тело ответа содержит детали ошибки валидации Pydantic.
    """
    word = create_word(session)
    vocabulary = create_vocabulary(session)

    data = {
        "word_id": word.word_id,
        "translation_id": -1,
        "vocabulary_id": vocabulary.vocabulary_id,
    }

    response = client.post("/entries", json=data)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert "detail" in response.json()


def test_entry_create_returns_not_found_error_if_there_is_no_such_word(session):
    """
    Тест проверяет, что при попытке создать запись с несуществующим word_id
    эндпоинт POST /entries возвращает ошибку 404.

    Предусловия:
        - Созданы перевод и словарь через фабрики.

    Действие:
        - Выполняется POST-запрос с word_id = 9999 (несуществующим).

    Ожидаемый результат:
        - HTTP-статус 404 Not Found.
        - Тело ответа содержит detail с сообщением об отсутствии слова.
    """
    translation = create_translation(session)
    vocabulary = create_vocabulary(session)

    data = {
        "word_id": 9999,
        "translation_id": translation.translation_id,
        "vocabulary_id": vocabulary.vocabulary_id,
    }

    response = client.post("/entries", json=data)
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": f"Слова с id=9999 не существует"}


def test_entry_create_returns_not_found_error_if_there_is_no_translation(session):
    """
    Тест проверяет, что при попытке создать запись с несуществующим translation_id
    эндпоинт POST /entries возвращает ошибку 404.

    Предусловия:
        - Созданы слово и словарь через фабрики.

    Действие:
        - Выполняется POST-запрос с translation_id = 9999 (несуществующим).

    Ожидаемый результат:
        - HTTP-статус 404 Not Found.
        - Тело ответа содержит detail с сообщением об отсутствии перевода.
    """
    word = create_word(session)
    vocabulary = create_vocabulary(session)

    data = {
        "word_id": word.word_id,
        "translation_id": 9999,
        "vocabulary_id": vocabulary.vocabulary_id,
    }

    response = client.post("/entries", json=data)
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": f"Перевода слова с id=9999 не существует"}


def test_entry_create_returns_not_found_error_if_there_is_no_vocabulary(session):
    """
    Тест проверяет, что при попытке создать запись с несуществующим vocabulary_id
    эндпоинт POST /entries возвращает ошибку 404.

    Предусловия:
        - Созданы слово и перевод через фабрики.

    Действие:
        - Выполняется POST-запрос с vocabulary_id = 9999 (несуществующим).

    Ожидаемый результат:
        - HTTP-статус 404 Not Found.
        - Тело ответа содержит detail с сообщением об отсутствии словаря.
    """
    word = create_word(session)
    translation = create_translation(session)

    data = {
        "word_id": word.word_id,
        "translation_id": translation.translation_id,
        "vocabulary_id": 9999,
    }

    response = client.post("/entries", json=data)
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": f"Словаря с id=9999 не существует"}


def test_entry_update_is_successful(session):
    """
    Тест проверяет успешное обновление существующей записи через эндпоинт PUT /entries/{entry_id}.

    Предусловия:
        - В базе данных создана запись через фабрику create_entry().

    Действие:
        - Выполняется PUT-запрос с JSON-данными, содержащими новые word_id, translation_id, vocabulary_id
          (используем существующие сущности).
        - В пути передаётся entry_id существующей записи.

    Ожидаемый результат:
        - HTTP-статус 202 Accepted.
        - Тело ответа содержит обновлённую запись с изменёнными полями.
    """
    original_entry = create_entry(session)
    suffix = _unique_suffix()
    new_word = create_word(session, text=f"word_{suffix}")
    new_translation = create_translation(session, text=f"trans_{suffix}")
    new_vocabulary = create_vocabulary(session, name=f"vocab_{suffix}")

    data = {
        "word_id": new_word.word_id,
        "translation_id": new_translation.translation_id,
        "vocabulary_id": new_vocabulary.vocabulary_id,
    }

    response = client.put(f"/entries/{original_entry.entry_id}", json=data)
    assert response.status_code == status.HTTP_202_ACCEPTED
    actual_json = response.json()
    assert actual_json["word_id"] == data["word_id"]
    assert actual_json["translation_id"] == data["translation_id"]
    assert actual_json["vocabulary_id"] == data["vocabulary_id"]


def test_entry_update_negative_vocabulary_id_returns_422_error(session):
    """
    Тест проверяет, что при попытке обновить запись с отрицательным vocabulary_id
    эндпоинт PUT /entries/{entry_id} возвращает ошибку валидации 422.

    Предусловия:
        - Создана запись через фабрику.
        - Созданы новые слово и перевод.

    Действие:
        - Выполняется PUT-запрос с vocabulary_id = -1.

    Ожидаемый результат:
        - HTTP-статус 422 Unprocessable Entity.
        - Тело ответа содержит детали ошибки валидации Pydantic.
    """
    entry = create_entry(session)
    suffix = _unique_suffix()
    word = create_word(session, text=f"word_{suffix}")
    translation = create_translation(session, text=f"trans_{suffix}")

    data = {
        "word_id": word.word_id,
        "translation_id": translation.translation_id,
        "vocabulary_id": -1,
    }

    response = client.put(f"/entries/{entry.entry_id}", json=data)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert "detail" in response.json()


def test_entry_update_negative_word_id_returns_422_error(session):
    """
    Тест проверяет, что при попытке обновить запись с отрицательным word_id
    эндпоинт PUT /entries/{entry_id} возвращает ошибку валидации 422.

    Предусловия:
        - Создана запись через фабрику.
        - Созданы новый перевод и словарь.

    Действие:
        - Выполняется PUT-запрос с word_id = -1.

    Ожидаемый результат:
        - HTTP-статус 422 Unprocessable Entity.
        - Тело ответа содержит детали ошибки валидации Pydantic.
    """
    entry = create_entry(session)
    suffix = _unique_suffix()
    translation = create_translation(session, text=f"trans_{suffix}")
    vocabulary = create_vocabulary(session, name=f"vocab_{suffix}")

    data = {
        "word_id": -1,
        "translation_id": translation.translation_id,
        "vocabulary_id": vocabulary.vocabulary_id,
    }

    response = client.put(f"/entries/{entry.entry_id}", json=data)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert "detail" in response.json()


def test_entry_update_negative_translation_id_returns_422_error(session):
    """
    Тест проверяет, что при попытке обновить запись с отрицательным translation_id
    эндпоинт PUT /entries/{entry_id} возвращает ошибку валидации 422.

    Предусловия:
        - Создана запись через фабрику.
        - Созданы новое слово и словарь.

    Действие:
        - Выполняется PUT-запрос с translation_id = -1.

    Ожидаемый результат:
        - HTTP-статус 422 Unprocessable Entity.
        - Тело ответа содержит детали ошибки валидации Pydantic.
    """
    entry = create_entry(session)
    suffix = _unique_suffix()
    word = create_word(session, text=f"word_{suffix}")
    vocabulary = create_vocabulary(session, name=f"vocab_{suffix}")

    data = {
        "word_id": word.word_id,
        "translation_id": -1,
        "vocabulary_id": vocabulary.vocabulary_id,
    }

    response = client.put(f"/entries/{entry.entry_id}", json=data)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert "detail" in response.json()


def test_entry_update_returns_not_found_error_if_there_is_no_such_word(session):
    """
    Тест проверяет, что при попытке обновить запись, указав несуществующий word_id,
    эндпоинт PUT /entries/{entry_id} возвращает ошибку 404.

    Предусловия:
        - Создана запись через фабрику.
        - Созданы новый перевод и словарь.

    Действие:
        - Выполняется PUT-запрос с word_id = 9999 (несуществующим).

    Ожидаемый результат:
        - HTTP-статус 404 Not Found.
        - Тело ответа содержит detail с сообщением об отсутствии слова.
    """
    entry = create_entry(session)
    suffix = _unique_suffix()
    translation = create_translation(session, text=f"trans_{suffix}")
    vocabulary = create_vocabulary(session, name=f"vocab_{suffix}")

    data = {
        "word_id": 9999,
        "translation_id": translation.translation_id,
        "vocabulary_id": vocabulary.vocabulary_id,
    }

    response = client.put(f"/entries/{entry.entry_id}", json=data)
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": f"Слова с id=9999 не существует"}


def test_entry_update_returns_not_found_error_if_there_is_no_translation(session):
    """
    Тест проверяет, что при попытке обновить запись, указав несуществующий translation_id,
    эндпоинт PUT /entries/{entry_id} возвращает ошибку 404.

    Предусловия:
        - Создана запись через фабрику.
        - Созданы новое слово и словарь.

    Действие:
        - Выполняется PUT-запрос с translation_id = 9999 (несуществующим).

    Ожидаемый результат:
        - HTTP-статус 404 Not Found.
        - Тело ответа содержит detail с сообщением об отсутствии перевода.
    """
    entry = create_entry(session)
    suffix = _unique_suffix()
    word = create_word(session, text=f"word_{suffix}")
    vocabulary = create_vocabulary(session, name=f"vocab_{suffix}")

    data = {
        "word_id": word.word_id,
        "translation_id": 9999,
        "vocabulary_id": vocabulary.vocabulary_id,
    }

    response = client.put(f"/entries/{entry.entry_id}", json=data)
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": f"Перевода слова с id=9999 не существует"}


def test_entry_update_returns_not_found_error_if_there_is_no_vocabulary(session):
    """
    Тест проверяет, что при попытке обновить запись, указав несуществующий vocabulary_id,
    эндпоинт PUT /entries/{entry_id} возвращает ошибку 404.

    Предусловия:
        - Создана запись через фабрику.
        - Созданы новое слово и перевод.

    Действие:
        - Выполняется PUT-запрос с vocabulary_id = 9999 (несуществующим).

    Ожидаемый результат:
        - HTTP-статус 404 Not Found.
        - Тело ответа содержит detail с сообщением об отсутствии словаря.
    """
    entry = create_entry(session)
    suffix = _unique_suffix()
    word = create_word(session, text=f"word_{suffix}")
    translation = create_translation(session, text=f"trans_{suffix}")

    data = {
        "word_id": word.word_id,
        "translation_id": translation.translation_id,
        "vocabulary_id": 9999,
    }

    response = client.put(f"/entries/{entry.entry_id}", json=data)
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": f"Словаря с id=9999 не существует"}
