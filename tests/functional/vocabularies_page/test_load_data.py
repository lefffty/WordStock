import pytest_asyncio
import re
import pytest
from playwright.async_api import async_playwright, expect

from tests.conftest import test_server


@pytest_asyncio.fixture(scope="function")
async def dictionaries_page(test_server):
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
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,
            args=[
                "--window-position=0,0",
                "--start-maximized",
            ],
        )
        page = await browser.new_page()
        await page.goto("http://127.0.0.1:8000/")

        response = await page.request.post(
            "http://127.0.0.1:8000/vocabulary",
            data={
                "name": "test vocabulary",
            },
        )
        assert response.ok

        await page.goto("http://127.0.0.1:8000/")

        menu_toggle = page.locator(".menu-toggle")
        sidebar = page.locator(".sidebar")
        dict_menu = page.locator("[data-page='dictionaries']")

        await menu_toggle.click(force=True)

        await expect(sidebar).to_have_class(re.compile(r"\bopen\b"), timeout=5000)

        await dict_menu.scroll_into_view_if_needed()
        await dict_menu.click(force=True)

        yield page

        await browser.close()


@pytest.mark.asyncio
async def test_vocabulary_card_contains_valid_data(dictionaries_page):
    @pytest.mark.asyncio
    async def test_vocabulary_card_contains_valid_data(dictionaries_page):
        """
        Проверяет, что карточка словаря содержит корректные данные: название и количество слов.

        Предусловия:
            - На странице уже есть один словарь (созданный в фикстуре dictionaries_page).
            - Карточка словаря загружена и видима на странице.

        Действие:
            - Ожидание появления карточки словаря (.vocabulary-card).
            - Проверка видимости первой карточки.
            - Проверка видимости заголовка (h3) и первого параграфа (p).
            - Сравнение текста заголовка с ожидаемым именем "test vocabulary".
            - Сравнение текста параграфа с ожидаемым количеством слов " Слов: 0".

        Ожидаемый результат:
            - Карточка видима.
            - Заголовок содержит правильное имя словаря.
            - Параграф содержит правильное количество слов (0).
        """
        await dictionaries_page.wait_for_selector(
            ".vocabulary-card",
            timeout=10000,
            state="visible"
        )
        card = dictionaries_page.locator(".vocabulary-card").first
        await expect(card).to_be_visible()
        header = card.locator("h3")
        p = card.locator("p").first

        await expect(header).to_be_visible()
        await expect(p).to_be_visible()

        await expect(header).to_have_text("test vocabulary")
        await expect(p).to_have_text(" Слов: 0")
    await dictionaries_page.wait_for_selector(
        ".vocabulary-card",
        timeout=10000,
        state="visible"
    )
    card = dictionaries_page.locator(".vocabulary-card").first
    await expect(card).to_be_visible()
    header = card.locator("h3")
    p = card.locator("p").first

    await expect(header).to_be_visible()
    await expect(p).to_be_visible()

    await expect(header).to_have_text("test vocabulary")
    await expect(p).to_have_text(" Слов: 0")
