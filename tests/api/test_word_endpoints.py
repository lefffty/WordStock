from fastapi import status

from core.settings import settings

from tests.conftest import (
    client,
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
        "text": "a" * (settings.WORD_TEXT_MAX_LENGTH + 1),
    }

    response = client.post("/words", json=data)

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
