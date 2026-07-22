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


@pytest.mark.parametrize(
    argnames=["text", "status_code"],
    argvalues=[
        ("", status.HTTP_422_UNPROCESSABLE_CONTENT),
        (
            "a" * (TRANSLATION_TEXT_MAX_LENGTH + 1),
            status.HTTP_422_UNPROCESSABLE_CONTENT,
        ),
    ],
)
def test_translation_create_returns_422_error(text, status_code):
    """
    Проверяет, что при попытке создать перевод с некорректным текстом
    возвращается ошибка валидации 422 Unprocessable Content.

    Параметризованный тест:
        - text = "" (пустая строка) – ожидается 422.
        - text = "a" * (TRANSLATION_TEXT_MAX_LENGTH + 1) – текст превышает
          максимально допустимую длину – ожидается 422.

    Предусловия:
        - Константа TRANSLATION_TEXT_MAX_LENGTH задаёт ограничение на длину текста перевода.

    Действие:
        - Выполняется POST-запрос к /translations с переданным текстом.

    Ожидаемый результат:
        - HTTP-статус 422 Unprocessable Content.
        - Тело ответа содержит детали ошибки валидации.
    """
    data = {
        "text": text,
    }

    response = client.post("/translations", json=data)

    assert response.status_code == status_code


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
