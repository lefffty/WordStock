from fastapi import status

from core.constants import WORD_TEXT_MAX_LENGTH

from tests.conftest import (
    client,
    test_words,
)


def test_create_word():
    data = {
        "text": "blabla",
    }

    response = client.post("/words", json=data)

    assert response.status_code == status.HTTP_201_CREATED


def test_create_word_with_empty_text_returns_422_error():
    data = {
        "text": "",
    }

    response = client.post("/words", json=data)

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_create_word_with_too_long_text_returns_422_error():
    data = {
        "text": "a" * (WORD_TEXT_MAX_LENGTH + 1),
    }

    response = client.post("/words", json=data)

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_words_list(test_words):
    response = client.get("/words/list")
    actual_json = response.json()

    assert response.status_code == status.HTTP_200_OK
    assert len(actual_json) == len(test_words)
    assert test_words[0].text == actual_json[0]["text"]
    assert test_words[1].text == actual_json[1]["text"]
