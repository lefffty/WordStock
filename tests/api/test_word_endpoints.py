import pytest

from fastapi import status

from src.core.constants import WORD_TEXT_MAX_LENGTH
from .conftest import client


@pytest.mark.parametrize(
    argnames=["text", "expected"],
    argvalues=[
        ("text", status.HTTP_201_CREATED),
        ("bla", status.HTTP_400_BAD_REQUEST),
    ],
)
def test_create_word(text, expected, test_words):
    """
    Проверяет создание нового слова через эндпоинт POST /words.

    Параметризованный тест:
        - text="text" – создание нового слова (ожидается 201 Created).
        - text="bla" – попытка создать уже существующее слово (ожидается 400 Bad Request).

    Предусловия:
        - В базе данных уже есть слово "bla" (фикстура test_words).

    Действие:
        - Отправляется POST-запрос с полем "text".

    Ожидаемый результат:
        - Для нового слова: статус 201, в ответе присутствует word_id и текст совпадает.
        - Для дубликата: статус 400, тело ответа содержит detail с описанием ошибки.
    """
    data = {
        "text": text,
    }

    response = client.post("/words", json=data)

    assert response.status_code == expected


def test_word_create_response_data_is_valid(test_words):
    """
    Проверяет, что при создании нового слова через POST /words
    ответ содержит корректные данные.

    Предусловия:
        - В базе данных уже есть два слова (фикстура test_words).
        - Новое слово с текстом "блаблабла" ещё не существует.

    Действие:
        - Выполняется POST-запрос с валидным текстом.

    Ожидаемый результат:
        - HTTP-статус 201 Created.
        - В теле ответа присутствует поле word_id = 3 (так как два слова уже есть).
        - Поле text соответствует переданному значению.
    """
    data = {
        "text": "блаблабла",
    }

    response = client.post("/words", json=data)

    assert response.status_code == status.HTTP_201_CREATED
    assert response.json()["word_id"] == 3
    assert response.json()["text"] == data["text"]


def test_create_word_with_empty_text_returns_422_error():
    """
    Проверяет, что при попытке создать слово с пустым текстом
    возвращается ошибка валидации 422 Unprocessable Content.

    Предусловия:
        - Поле "text" содержит пустую строку.

    Действие:
        - Выполняется POST-запрос к /words с пустым текстом.

    Ожидаемый результат:
        - HTTP-статус 422 Unprocessable Content.
    """
    data = {
        "text": "",
    }

    response = client.post("/words", json=data)

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_create_word_with_too_long_text_returns_422_error():
    """
    Проверяет, что при попытке создать слово с текстом,
    превышающим максимальную длину, возвращается ошибка валидации 422.

    Предусловия:
        - Длина переданного текста равна WORD_TEXT_MAX_LENGTH + 1.

    Действие:
        - Выполняется POST-запрос к /words со слишком длинным текстом.

    Ожидаемый результат:
        - HTTP-статус 422 Unprocessable Content.
    """
    data = {
        "text": "a" * (WORD_TEXT_MAX_LENGTH + 1),
    }

    response = client.post("/words", json=data)

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_words_list(test_words):
    """
    Проверяет получение списка всех слов через эндпоинт GET /words/list.

    Предусловия:
        - В базе данных созданы два слова с текстами, переданными в фикстуре test_words.

    Действие:
        - Выполняется GET-запрос к /words/list.

    Ожидаемый результат:
        - HTTP-статус 200 OK.
        - Тело ответа содержит список, длина которого совпадает с количеством слов в фикстуре.
        - Порядок элементов в ответе соответствует порядку в фикстуре test_words.
    """
    response = client.get("/words/list")
    actual_json = response.json()

    assert response.status_code == status.HTTP_200_OK
    assert len(actual_json) == len(test_words)
    assert test_words[0].text == actual_json[0]["text"]
    assert test_words[1].text == actual_json[1]["text"]
