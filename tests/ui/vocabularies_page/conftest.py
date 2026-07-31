import pytest
import re
import tempfile
import os
import json

from playwright.sync_api import sync_playwright, expect


@pytest.fixture(scope="function")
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
        page.goto("http://127.0.0.1:8000/")

        response = page.request.post(
            "http://127.0.0.1:8000/vocabulary",
            data={
                "name": "test vocabulary",
            },
        )
        assert response.ok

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


@pytest.fixture(scope="function")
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
