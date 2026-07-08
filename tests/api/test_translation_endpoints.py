from fastapi import status

from core.settings import settings
from tests.conftest import (
    client,
    test_translations
)


def test_translation_create():
    data = {
        "text": "blabla",
    }

    response = client.post("/translations", json=data)

    assert response.status_code == status.HTTP_201_CREATED
    assert response.json()["translation_id"] == 1
    assert response.json()["text"] == "blabla"


def test_translation_create_with_empty_text_returns_422_error():
    data = {
        "text": "",
    }

    response = client.post("/translations", json=data)

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_translation_create_with_too_long_text_returns_422_error():
    data = {
        "text": "a" * (settings.TRANSLATION_TEXT_MAX_LENGTH + 1),
    }

    response = client.post("/translations", json=data)

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_translation_list(test_translations):
    response = client.get("/translations/list")
    actual_json = response.json()

    assert len(actual_json) == 2
    assert actual_json[0]["text"] == "бла"
    assert actual_json[1]["text"] == "блабла"
