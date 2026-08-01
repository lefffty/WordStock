import pytest
import tempfile
import json
import os
import re

from playwright.sync_api import sync_playwright, expect

from src.models.dictation import DictationDirection


@pytest.fixture
def home_page_fixture(test_server):
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=False,
            args=[
                "--window-position=0,0",
                "--start-maximized",
            ],
        )

        page = browser.new_page()
        page.goto("http://127.0.0.1:8000/")

        yield page

        browser.close()


@pytest.fixture
def dictionaries_page(test_server):
    """
    Фикстура, открывающая страницу со списком словарей.
    Перед открытием страницы создаётся тестовый словарь через API,
    чтобы на странице была хотя бы одна карточка.

    Шаги:
        1. Запуск браузера Chromium с развёрнутым окном.
        2. Открытие главной страницы приложения.
        3. Создание тестового словаря через API (POST /vocabulary).
        4. Повторный переход на главную страницу.
        5. Открытие бокового меню и переход на страницу "Список словарей".
        6. Возврат объекта page для использования в тестах.
        7. Закрытие браузера после завершения теста.

    Возвращает:
        Page: объект страницы Playwright, готовый к использованию.
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=False,
            args=[
                "--window-position=0,0",
                "--start-maximized",
            ],
        )
        page = browser.new_page()

        response = page.request.post(
            "http://127.0.0.1:8000/vocabulary",
            data={
                "name": "test vocabulary",
            },
        )
        assert response.ok, f"Не удалось создать словарь без записей: {response.text()}"

        response = page.request.post(
            "http://127.0.0.1:8000/vocabulary",
            data={
                "name": "test vocabulary name",
            },
        )
        assert response.ok, "Не удалось создать словарь с записями"
        vocabulary_id = response.json().get("vocabulary_id")

        response = page.request.post(
            "http://127.0.0.1:8000/words", data={"text": "word"}
        )
        assert response.ok, "Не удалось создать слово"
        word_id = response.json().get("word_id")

        response = page.request.post(
            "http://127.0.0.1:8000/translations", data={"text": "слово"}
        )
        assert response.ok, "Не удалось создать перевод"
        translation_id = response.json().get("translation_id")

        response = page.request.post(
            "http://127.0.0.1:8000/entries",
            data={
                "vocabulary_id": vocabulary_id,
                "word_id": word_id,
                "translation_id": translation_id,
            },
        )
        assert response.ok, "Не удалось создать запись в словаре"

        response = page.request.post(
            "http://127.0.0.1:8000/dictation",
            data={
                "vocabulary_id": vocabulary_id,
                "n_correct": 1,
                "direction": DictationDirection.WORD_TO_TRANSLATION.value,
            },
        )
        assert (
            response.ok
        ), "Не удалось записать результаты диктанта по заданному словарю"

        page.goto("http://127.0.0.1:8000/")

        menu_toggle = page.locator(".menu-toggle")
        sidebar = page.locator(".sidebar")
        dict_menu = page.locator("[data-page='dictionaries']")

        menu_toggle.click(force=True)

        expect(sidebar).to_have_class(re.compile(r"\bopen\b"), timeout=5000)

        dict_menu.scroll_into_view_if_needed()
        dict_menu.click(force=True)

        yield page

        browser.close()


@pytest.fixture
def empty_dictionaries_page(test_server):
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=False,
            args=[
                "--window-position=0,0",
                "--start-maximized",
            ],
        )
        page = browser.new_page()
        page.goto("http://127.0.0.1:8000/")

        menu_toggle = page.locator(".menu-toggle")
        sidebar = page.locator(".sidebar")
        dict_menu = page.locator("[data-page='dictionaries']")

        menu_toggle.click(force=True)

        expect(sidebar).to_have_class(re.compile(r"\bopen\b"), timeout=5000)

        dict_menu.scroll_into_view_if_needed()
        dict_menu.click(force=True)

        yield page

        browser.close()


@pytest.fixture
def vocabulary_without_entries_page(dictionaries_page):
    card = dictionaries_page.locator(".vocabulary-card").nth(0)
    card.scroll_into_view_if_needed()
    card.click(force=True)

    yield dictionaries_page


@pytest.fixture
def vocabulary_with_entries_and_dictations_page(dictionaries_page):
    card = dictionaries_page.locator(".vocabulary-card").nth(1)
    card.scroll_into_view_if_needed()
    card.click(force=True)

    yield dictionaries_page


@pytest.fixture
def vocabulary_with_entries_dictation_page(vocabulary_with_entries_and_dictations_page):
    dictation_btn = vocabulary_with_entries_and_dictations_page.locator(
        "#dictation-btn"
    )
    dictation_btn.click(force=True)

    modal_window = vocabulary_with_entries_and_dictations_page.locator(".swal2-modal")

    input_field = modal_window.locator("select")
    input_field.select_option("word_to_translation")

    confirm_btn = modal_window.locator(".swal2-confirm")
    confirm_btn.click(force=True)

    modal_window.wait_for(
        state="hidden",
        timeout=5000,
    )

    vocabulary_with_entries_and_dictations_page.wait_for_selector(
        "#btn-submit",
        state="visible",
        timeout=5000,
    )

    yield vocabulary_with_entries_and_dictations_page


@pytest.fixture(scope="session")
def dictionary_data():
    json_data = [
        {
            "word": "test_word",
            "translation": "test_translation",
        }
    ]

    fd, file_path = tempfile.mkstemp(suffix=".json")

    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(json_data, f, ensure_ascii=False, indent=4)
        f.flush()

    yield file_path

    if os.path.exists(file_path):
        os.remove(file_path)


def pytest_collection_modifyitems(config, items):
    folder_path = os.path.dirname(__file__)
    for item in items:
        if str(item.fspath).startswith(folder_path):
            item.add_marker(pytest.mark.ui)
