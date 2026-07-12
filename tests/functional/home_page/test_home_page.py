import pytest
import re

from playwright.async_api import async_playwright, expect


@pytest.mark.asyncio
async def test_home_page_elements_visible():
    """
    Тест проверяет отображение основных элементов на главной странице.

    Предусловия:
        - Приложение запущено и доступно по адресу http://127.0.0.1:8000/.

    Действие:
        - Открывается главная страница.
        - Проверяется наличие заголовка "Добро пожаловать в WordStock!".
        - Проверяется наличие параграфа "Это главная страница приложения.".
        - Проверяется, что боковая панель (`.sidebar`) не содержит класс `open`.
        - Проверяется, что затемнение (`.overlay`) не содержит класс `active`.

    Ожидаемый результат:
        - Все элементы отображаются корректно, боковая панель и затемнение скрыты.
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        await page.goto("http://127.0.0.1:8000/")

        header = page.locator("#page-home h1")
        await expect(header).to_have_text("Добро пожаловать в WordStock!")

        paragraph = page.locator("#page-home p")
        await expect(paragraph).to_have_text("Это главная страница приложения.")

        sidebar = page.locator(".sidebar")
        await expect(sidebar).not_to_have_class("open")

        overlay = page.locator(".overlay")
        await expect(overlay).not_to_have_class("active")

        await browser.close()


@pytest.mark.asyncio
async def test_sidebar_toggle_by_overlay():
    """
    Тест проверяет открытие и закрытие боковой панели по клику на затемнение.

    Предусловия:
        - Главная страница загружена.
        - Боковая панель скрыта.

    Действие:
        - Клик по кнопке-гамбургеру (`.menu-toggle`) открывает панель.
        - Проверяется, что панель получает класс `open`, а оверлей — `active`.
        - Клик по координатам вне панели (имитация клика на оверлей).
        - Проверяется, что панель теряет класс `open`, а оверлей — `active`.

    Ожидаемый результат:
        - Боковая панель открывается и закрывается корректно при клике на затемнение.
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        await page.goto("http://127.0.0.1:8000/")

        menu_toggle = page.locator(".menu-toggle")
        sidebar = page.locator(".sidebar")
        overlay = page.locator(".overlay")

        await menu_toggle.click(force=True)
        await expect(sidebar).to_have_class(re.compile(r"\bopen\b"), timeout=5000)
        await expect(overlay).to_have_class(re.compile(r"\bactive\b"), timeout=5000)

        await page.wait_for_timeout(200)

        await page.mouse.click(500, 200)

        await expect(sidebar).not_to_have_class(re.compile(r"\bopen\b"), timeout=5000)
        await expect(overlay).not_to_have_class(re.compile(r"\bactive\b"), timeout=5000)

        await browser.close()


@pytest.mark.asyncio
async def test_sidebar_toggle_by_close_button():
    """
    Тест проверяет открытие и закрытие боковой панели по кнопке закрытия (крестик).

    Предусловия:
        - Главная страница загружена в окне с разрешением 1920x1080.
        - Боковая панель скрыта.

    Действие:
        - Клик по кнопке-гамбургеру открывает панель.
        - Проверяется, что панель и оверлей получили соответствующие классы.
        - Кнопка закрытия (`.close-btn`) прокручивается в область видимости и кликается.
        - Проверяется, что панель и оверлей потеряли классы `open` и `active`.

    Ожидаемый результат:
        - Боковая панель открывается и закрывается корректно при клике на крестик.
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        await page.set_viewport_size(
            {
                "width": 1920,
                "height": 1080,
            }
        )
        await page.goto("http://127.0.0.1:8000/")

        menu_toggle = page.locator(".menu-toggle")
        sidebar = page.locator(".sidebar")
        overlay = page.locator(".overlay")
        close_btn = page.locator(".close-btn")

        await menu_toggle.click(force=True)

        await expect(sidebar).to_have_class(re.compile(r"\bopen\b"), timeout=5000)
        await expect(overlay).to_have_class(re.compile(r"\bactive\b"), timeout=5000)

        await expect(close_btn).to_be_visible(timeout=5000)
        await close_btn.scroll_into_view_if_needed()
        await close_btn.click(force=True)

        await expect(sidebar).not_to_have_class(re.compile(r"\bopen\b"), timeout=5000)
        await expect(overlay).not_to_have_class(re.compile(r"\bactive\b"), timeout=5000)

        await browser.close()


@pytest.mark.asyncio
async def test_sidebar_toggle_by_escape():
    """
    Тест проверяет закрытие боковой панели по клавише Escape.

    Предусловия:
        - Главная страница загружена.
        - Боковая панель скрыта.

    Действие:
        - Клик по кнопке-гамбургеру открывает панель.
        - Проверяется, что панель и оверлей получили классы `open` и `active`.
        - Нажатие клавиши Escape.
        - Проверяется, что панель и оверлей потеряли классы `open` и `active`.

    Ожидаемый результат:
        - Боковая панель закрывается по нажатию Escape.
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        await page.goto("http://127.0.0.1:8000/")

        menu_toggle = page.locator(".menu-toggle")
        overlay = page.locator(".overlay")
        sidebar = page.locator(".sidebar")

        await menu_toggle.click(force=True)
        await expect(sidebar).to_have_class(re.compile(r"\bopen\b"), timeout=5000)
        await expect(overlay).to_have_class(re.compile(r"\bactive\b"), timeout=5000)

        await page.keyboard.press("Escape")
        await expect(sidebar).not_to_have_class(re.compile(r"\bopen\b"), timeout=5000)
        await expect(overlay).not_to_have_class(re.compile(r"\bactive\b"), timeout=5000)

        await browser.close()


@pytest.mark.asyncio
async def test_navigation_to_dictionaries():
    """
    Тест проверяет навигацию на страницу списка словарей и возврат на главную.

    Предусловия:
        - Главная страница загружена в окне с разрешением 1920x1080.
        - Боковая панель скрыта.

    Действие:
        - Открывается боковая панель по клику на гамбургер.
        - Ожидается появление класса `open` у панели.
        - Клик по пункту меню "Список словарей" (data-page="dictionaries").
        - Проверяется, что главная страница скрыта, а контейнер словарей виден.
        - Ожидается появление карточек словарей или сетки словарей.
        - Открывается панель снова и кликается пункт "Главная".
        - Проверяется, что главная страница видна, а контейнер словарей скрыт.

    Ожидаемый результат:
        - Переход на страницу списка словарей и возврат на главную работают корректно.
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        await page.set_viewport_size(
            {
                "width": 1920,
                "height": 1080,
            }
        )
        await page.goto("http://127.0.0.1:8000/")

        menu_toggle = page.locator(".menu-toggle")
        home = page.locator("#page-home")
        dictionaries = page.locator("#page-dictionaries")
        dict_menu = page.locator("[data-page='dictionaries']")

        await menu_toggle.click(force=True)
        await expect(page.locator(".sidebar")).to_have_class(
            re.compile(r"\bopen\b"), timeout=5000
        )

        await dict_menu.scroll_into_view_if_needed()
        await dict_menu.click(force=True)

        await expect(home).not_to_be_visible()
        await expect(dictionaries).to_be_visible()

        await page.wait_for_selector(
            ".vocabulary-card, .vocabulary-grid", state="visible"
        )

        home_menu = page.locator('[data-page="home"]')
        menu_toggle = page.locator(".menu-toggle")

        await menu_toggle.click(force=True)
        await menu_toggle.wait_for(timeout=5000)

        await home_menu.click(force=True)

        await expect(home).to_be_visible()
        await expect(dictionaries).not_to_be_visible()

        await browser.close()
