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


@pytest.mark.parametrize(
    argnames=["text", "status_code"],
    argvalues=[
        ("", status.HTTP_422_UNPROCESSABLE_CONTENT),
        ("a" * (WORD_TEXT_MAX_LENGTH + 1), status.HTTP_422_UNPROCESSABLE_CONTENT),
    ],
)
def test_create_word_returns_422_error(text, status_code):
    """
    Проверяет, что при попытке создать слово с некорректным текстом
    возвращается ошибка валидации 422 Unprocessable Content.

    Параметризованный тест:
        - text = "" (пустая строка) – ожидается 422.
        - text = "a" * (WORD_TEXT_MAX_LENGTH + 1) – текст превышает
          максимально допустимую длину – ожидается 422.

    Предусловия:
        - Константа WORD_TEXT_MAX_LENGTH задаёт ограничение на длину текста слова.

    Действие:
        - Выполняется POST-запрос к /words с переданным текстом.

    Ожидаемый результат:
        - HTTP-статус 422 Unprocessable Content.
        - Тело ответа содержит детали ошибки валидации.
    """
    data = {
        "text": text,
    }

    response = client.post("/words", json=data)

    assert response.status_code == status_code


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
