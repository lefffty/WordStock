import re
from playwright.sync_api import sync_playwright, expect


def test_home_page_elements_visible():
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
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto("http://127.0.0.1:8000/")

        header = page.locator("#page-home h1")
        expect(header).to_have_text("Добро пожаловать в WordStock!")

        paragraph = page.locator("#page-home p")
        expect(paragraph).to_have_text("Это главная страница приложения.")

        sidebar = page.locator(".sidebar")
        expect(sidebar).not_to_have_class("open")

        overlay = page.locator(".overlay")
        expect(overlay).not_to_have_class("active")

        browser.close()


def test_sidebar_toggle_by_overlay():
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
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto("http://127.0.0.1:8000/")

        menu_toggle = page.locator(".menu-toggle")
        sidebar = page.locator(".sidebar")
        overlay = page.locator(".overlay")

        menu_toggle.click(force=True)
        expect(sidebar).to_have_class(re.compile(r"\bopen\b"), timeout=5000)
        expect(overlay).to_have_class(re.compile(r"\bactive\b"), timeout=5000)

        page.wait_for_timeout(200)

        page.mouse.click(500, 200)

        expect(sidebar).not_to_have_class(re.compile(r"\bopen\b"), timeout=5000)
        expect(overlay).not_to_have_class(re.compile(r"\bactive\b"), timeout=5000)

        browser.close()


def test_sidebar_toggle_by_close_button():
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
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.set_viewport_size(
            {
                "width": 1920,
                "height": 1080,
            }
        )
        page.goto("http://127.0.0.1:8000/")

        menu_toggle = page.locator(".menu-toggle")
        sidebar = page.locator(".sidebar")
        overlay = page.locator(".overlay")
        close_btn = page.locator(".close-btn")

        menu_toggle.click(force=True)

        expect(sidebar).to_have_class(re.compile(r"\bopen\b"), timeout=5000)
        expect(overlay).to_have_class(re.compile(r"\bactive\b"), timeout=5000)

        expect(close_btn).to_be_visible(timeout=5000)
        close_btn.scroll_into_view_if_needed()
        close_btn.click(force=True)

        expect(sidebar).not_to_have_class(re.compile(r"\bopen\b"), timeout=5000)
        expect(overlay).not_to_have_class(re.compile(r"\bactive\b"), timeout=5000)

        browser.close()


def test_sidebar_toggle_by_escape():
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
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto("http://127.0.0.1:8000/")

        menu_toggle = page.locator(".menu-toggle")
        overlay = page.locator(".overlay")
        sidebar = page.locator(".sidebar")

        menu_toggle.click(force=True)
        expect(sidebar).to_have_class(re.compile(r"\bopen\b"), timeout=5000)
        expect(overlay).to_have_class(re.compile(r"\bactive\b"), timeout=5000)

        page.keyboard.press("Escape")
        expect(sidebar).not_to_have_class(re.compile(r"\bopen\b"), timeout=5000)
        expect(overlay).not_to_have_class(re.compile(r"\bactive\b"), timeout=5000)

        browser.close()


def test_navigation_to_dictionaries(test_server):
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
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.set_viewport_size(
            {
                "width": 1920,
                "height": 1080,
            }
        )
        page.goto("http://127.0.0.1:8000/")

        menu_toggle = page.locator(".menu-toggle")
        home = page.locator("#page-home")
        dictionaries = page.locator("#page-dictionaries")
        dict_menu = page.locator("[data-page='dictionaries']")

        menu_toggle.click(force=True)
        expect(page.locator(".sidebar")).to_have_class(
            re.compile(r"\bopen\b"), timeout=5000
        )

        dict_menu.scroll_into_view_if_needed()
        dict_menu.click(force=True)

        expect(home).not_to_be_visible()
        expect(dictionaries).to_be_visible()

        page.wait_for_selector(
            "#vocabularies-header",
            timeout=15000,
            state="visible",
        )

        home_menu = page.locator('[data-page="home"]')
        menu_toggle = page.locator(".menu-toggle")

        menu_toggle.click(force=True)
        menu_toggle.wait_for(timeout=5000)

        home_menu.click(force=True)

        expect(home).to_be_visible()
        expect(dictionaries).not_to_be_visible()

        browser.close()
