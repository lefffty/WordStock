import pytest

from fastapi import status

from .conftest import client


class TestEntryCreate:
    """
    Набор тестов для эндпоинта создания записи в словаре (POST /entries).

    Проверяемые сценарии:
        - Успешное создание записи при валидных идентификаторах.
        - Ошибка валидации (422) при передаче отрицательных идентификаторов.
        - Ошибка 404 при попытке создать запись с несуществующим словом, переводом или словарём.
    """

    def test_entry_create_is_successful(self, test_vocabulary_with_entries):
        """
        Тест проверяет успешное создание записи (связи слово-перевод-словарь)
        через эндпоинт POST /entries.

        Предусловия:
            - В базе данных созданы слово, перевод и словарь через фабрики.

        Действие:
            - Выполняется POST-запрос с JSON-данными, содержащими word_id, translation_id, vocabulary_id.

        Ожидаемый результат:
            - HTTP-статус 201 Created.
        """

        data = {
            "word_id": 1,
            "translation_id": 2,
            "vocabulary_id": 1,
        }

        response = client.post("/entries", json=data)
        assert response.status_code == status.HTTP_201_CREATED

    @pytest.mark.parametrize(
        argnames=["word_id", "translation_id", "vocabulary_id", "entity"],
        argvalues=[
            (-1, 1, 1, "слова"),
            (1, -1, 1, "перевода слова"),
            (1, 1, -1, "словаря"),
        ],
    )
    def test_entry_create_returns_422_error(
        self,
        word_id,
        translation_id,
        vocabulary_id,
        entity,
        test_vocabulary_with_entries,
    ):
        """
        Проверяет, что при попытке создать запись с отрицательным идентификатором
        одного из связанных объектов (слово, перевод, словарь) возвращается ошибка валидации 422.

        Параметризованный тест:
            - word_id = -1, translation_id = 1, vocabulary_id = 1
            - word_id = 1, translation_id = -1, vocabulary_id = 1
            - word_id = 1, translation_id = 1, vocabulary_id = -1

        Предусловия:
            - В базе данных существует словарь с записями (фикстура test_vocabulary_with_entries).

        Действие:
            - Выполняется POST-запрос к /entries с указанными данными.

        Ожидаемый результат:
            - HTTP-статус 422 Unprocessable Content.
            - Тело ответа содержит поле "detail" с описанием ошибки валидации.
        """
        data = {
            "word_id": word_id,
            "translation_id": translation_id,
            "vocabulary_id": vocabulary_id,
        }

        response = client.post("/entries", json=data)

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
        assert (
            response.json()[0]["detail"]
            == f"Идентификатор {entity} должен быть больше или равен 1"
        )

    @pytest.mark.parametrize(
        argnames=["word_id", "translation_id", "vocabulary_id", "entity"],
        argvalues=[
            (9999, 1, 1, "Слова"),
            (1, 9999, 1, "Перевода слова"),
            (1, 1, 9999, "Словаря"),
        ],
    )
    def test_entry_create_returns_not_found_error_if_there_is_no_such_object(
        self,
        word_id,
        translation_id,
        vocabulary_id,
        entity,
        test_vocabulary_with_entries,
    ):
        """
        Проверяет, что при попытке создать запись с несуществующим идентификатором
        одного из связанных объектов (слово, перевод, словарь) возвращается ошибка 404.

        Параметризованный тест:
            - word_id = 9999 (несуществующее слово)
            - translation_id = 9999 (несуществующий перевод)
            - vocabulary_id = 9999 (несуществующий словарь)

        Предусловия:
            - В базе данных существует словарь с записями (фикстура test_vocabulary_with_entries).

        Действие:
            - Выполняется POST-запрос к /entries с указанными данными.

        Ожидаемый результат:
            - HTTP-статус 404 Not Found.
            - Тело ответа содержит detail с сообщением об отсутствии объекта.
        """
        data = {
            "word_id": word_id,
            "translation_id": translation_id,
            "vocabulary_id": vocabulary_id,
        }

        response = client.post("/entries", json=data)
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == {"detail": f"{entity} с id=9999 не существует"}


class TestEntryUpdate:
    """
    Набор тестов для эндпоинта обновления записи в словаре (PUT /entries/{entry_id}).

    Проверяемые сценарии:
        - Успешное обновление существующей записи.
        - Ошибка валидации (422) при передаче отрицательных идентификаторов.
        - Ошибка 404 при попытке обновить запись с несуществующим словом, переводом или словарём.
        - Ошибка 404 при обновлении несуществующей записи (если такой тест есть).
    """

    def test_entry_update_is_successful(self, test_vocabulary_with_entries):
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
        entry_id = 1
        data = {
            "word_id": 1,
            "translation_id": 2,
            "vocabulary_id": 1,
        }

        response = client.put(f"/entries/{entry_id}", json=data)
        assert response.status_code == status.HTTP_202_ACCEPTED
        actual_json = response.json()
        assert actual_json["word_id"] == data["word_id"]
        assert actual_json["translation_id"] == data["translation_id"]
        assert actual_json["vocabulary_id"] == data["vocabulary_id"]

    @pytest.mark.parametrize(
        argnames=["word_id", "translation_id", "vocabulary_id", "entry_id", "entity"],
        argvalues=[
            (-1, 2, 1, 1, "слова"),
            (1, -1, 1, 1, "перевода слова"),
            (1, 2, -1, 1, "словаря"),
        ],
    )
    def test_entry_update_returns_if_certain_object_id_is_negative(
        self,
        word_id,
        translation_id,
        vocabulary_id,
        entry_id,
        entity,
        test_vocabulary_with_entries,
    ):
        """
        Проверяет, что при попытке обновить запись, передав отрицательный идентификатор
        одного из связанных объектов (слово, перевод, словарь), возвращается ошибка валидации 422.

        Параметризованный тест:
            - word_id = -1, translation_id = 2, vocabulary_id = 1
            - word_id = 1, translation_id = -1, vocabulary_id = 1
            - word_id = 1, translation_id = 2, vocabulary_id = -1

        Предусловия:
            - В базе данных существует словарь с записями (фикстура test_vocabulary_with_entries).

        Действие:
            - Выполняется PUT-запрос к /entries/{entry_id} с указанными данными.

        Ожидаемый результат:
            - HTTP-статус 422 Unprocessable Content.
            - Тело ответа содержит поле "detail" с описанием ошибки валидации.
        """
        data = {
            "word_id": word_id,
            "translation_id": translation_id,
            "vocabulary_id": vocabulary_id,
        }

        response = client.put(f"/entries/{entry_id}", json=data)

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
        assert (
            response.json()[0]["detail"]
            == f"Идентификатор {entity} должен быть больше или равен 1"
        )

    @pytest.mark.parametrize(
        argnames=["word_id", "translation_id", "vocabulary_id", "entry_id", "entity"],
        argvalues=[
            (9999, 1, 1, 1, "Слова"),
            (1, 9999, 1, 1, "Перевода слова"),
            (1, 1, 9999, 1, "Словаря"),
        ],
    )
    def test_entry_update_returns_not_found_error_if_there_is_no_certain_object(
        self,
        word_id,
        translation_id,
        vocabulary_id,
        entry_id,
        entity,
        test_vocabulary_with_entries,
    ):
        """
        Проверяет, что при попытке обновить запись, передав несуществующий идентификатор
        одного из связанных объектов (слово, перевод, словарь), возвращается ошибка 404.

        Параметризованный тест:
            - word_id = 9999 (несуществующее слово)
            - translation_id = 9999 (несуществующий перевод)
            - vocabulary_id = 9999 (несуществующий словарь)

        Предусловия:
            - В базе данных существует словарь с записями (фикстура test_vocabulary_with_entries).

        Действие:
            - Выполняется PUT-запрос к /entries/{entry_id} с указанными данными.

        Ожидаемый результат:
            - HTTP-статус 404 Not Found.
            - Тело ответа содержит detail с сообщением об отсутствии объекта.
        """
        data = {
            "word_id": word_id,
            "translation_id": translation_id,
            "vocabulary_id": vocabulary_id,
        }

        response = client.put(f"/entries/{entry_id}", json=data)
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == {"detail": f"{entity} с id=9999 не существует"}


class TestEntryDelete:
    @pytest.mark.parametrize(
        argnames=["entry_id", "status_code"],
        argvalues=[
            (1, status.HTTP_204_NO_CONTENT),
            (999, status.HTTP_404_NOT_FOUND),
        ],
    )
    def test_entry_delete(self, entry_id, status_code, test_vocabulary_with_entries):
        response = client.delete(f"/entries/{entry_id}")

        assert response.status_code == status_code
