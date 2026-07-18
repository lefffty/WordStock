from fastapi import status

from src.core.constants import TRANSLATION_TEXT_MAX_LENGTH
from .conftest import client


def test_translation_create():
    """
    Тест успешного создания нового перевода.

    Предусловия:
        - В базе данных нет перевода с текстом "blabla".

    Действие:
        - Выполняется POST-запрос к /translations с валидными данными.

    Ожидаемый результат:
        - HTTP-статус 201 Created.
        - Тело ответа содержит созданный перевод с translation_id = 1 и текстом "blabla".
    """
    data = {
        "text": "blabla",
    }

    response = client.post("/translations", json=data)

    assert response.status_code == status.HTTP_201_CREATED
    assert response.json()["translation_id"] == 1
    assert response.json()["text"] == "blabla"


def test_translation_create_with_empty_text_returns_422_error():
    """
    Тест проверяет, что при попытке создать перевод с пустым текстом
    возвращается ошибка валидации 422.

    Предусловия:
        - Передан пустой текст в поле "text".

    Действие:
        - Выполняется POST-запрос к /translations с пустым текстом.

    Ожидаемый результат:
        - HTTP-статус 422 Unprocessable Content.
    """
    data = {
        "text": "",
    }

    response = client.post("/translations", json=data)

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_translation_create_with_too_long_text_returns_422_error():
    """
    Тест проверяет, что при попытке создать перевод с текстом,
    превышающим максимальную длину, возвращается ошибка валидации 422.

    Предусловия:
        - Длина переданного текста равна TRANSLATION_TEXT_MAX_LENGTH + 1.

    Действие:
        - Выполняется POST-запрос к /translations со слишком длинным текстом.

    Ожидаемый результат:
        - HTTP-статус 422 Unprocessable Content.
    """
    data = {
        "text": "a" * (TRANSLATION_TEXT_MAX_LENGTH + 1),
    }

    response = client.post("/translations", json=data)

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_translation_list(test_translations):
    """
    Тест проверяет получение списка всех переводов через эндпоинт GET /translations/list.

    Предусловия:
        - В базе данных созданы два перевода с текстами "бла" и "блабла"
          (фикстура test_translations).

    Действие:
        - Выполняется GET-запрос к /translations/list.

    Ожидаемый результат:
        - HTTP-статус 200 OK.
        - Тело ответа содержит список из двух переводов.
        - Первый перевод имеет текст "бла", второй — "блабла".
    """
    response = client.get("/translations/list")
    actual_json = response.json()

    assert len(actual_json) == 2
    assert actual_json[0]["text"] == "бла"
    assert actual_json[1]["text"] == "блабла"
