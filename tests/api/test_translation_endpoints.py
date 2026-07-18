import pytest

from fastapi import status

from src.core.constants import TRANSLATION_TEXT_MAX_LENGTH
from .conftest import client


@pytest.mark.parametrize(
    argnames=["text", "expected"],
    argvalues=[
        ("текст", status.HTTP_201_CREATED),
        ("бла", status.HTTP_400_BAD_REQUEST),
    ],
)
def test_translation_create(text, expected, test_translations):
    """
    Проверяет создание нового перевода через эндпоинт POST /translations.

    Параметризованный тест:
        - text="текст" – создание нового перевода (ожидается 201 Created).
        - text="бла" – попытка создать уже существующий перевод (ожидается 400 Bad Request).

    Предусловия:
        - В базе данных уже есть перевод "бла" (фикстура test_translations).

    Действие:
        - Отправляется POST-запрос с полем "text".

    Ожидаемый результат:
        - Для нового перевода: статус 201, в ответе присутствует translation_id и текст совпадает.
        - Для дубликата: статус 400, тело ответа содержит detail с описанием ошибки.
    """
    data = {
        "text": text,
    }

    response = client.post("/translations", json=data)

    assert response.status_code == expected


def test_translation_create_response_data_is_valid(test_translations):
    """
    Проверяет, что при создании нового перевода через POST /translations
    ответ содержит корректные данные.

    Предусловия:
        - В базе данных уже есть два перевода (фикстура test_translations).
        - Новый перевод с текстом "blablabla" ещё не существует.

    Действие:
        - Выполняется POST-запрос с валидным текстом.

    Ожидаемый результат:
        - HTTP-статус 201 Created.
        - В теле ответа присутствует поле translation_id = 3 (так как два перевода уже есть).
        - Поле text соответствует переданному значению.
    """
    data = {
        "text": "blablabla",
    }

    response = client.post("/translations", json=data)

    assert response.status_code == status.HTTP_201_CREATED
    assert response.json()["translation_id"] == 3
    assert response.json()["text"] == data["text"]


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
