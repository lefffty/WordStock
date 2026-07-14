from playwright.sync_api import expect

from tests.conftest import dictionaries_page, empty_dictionaries_page


def test_header_is_displayed(dictionaries_page):
    """
    Проверяет, что на странице со списком словарей отображается заголовок "Мои словари".

    Предусловия:
        - Страница списка словарей загружена.
        - Заголовок должен присутствовать в DOM.

    Действие:
        - Поиск элемента h1 внутри контейнера #page-dictionaries.
        - Проверка текста заголовка.

    Ожидаемый результат:
        - Заголовок "Мои словари" виден и содержит правильный текст.
    """
    header = dictionaries_page.locator("#page-dictionaries h1")
    expect(header).to_have_text("Мои словари", timeout=5000)


def test_create_new_vocabulary_button_is_displayed(dictionaries_page):
    """
    Проверяет, что кнопка создания нового словаря отображается на странице.

    Предусловия:
        - Страница списка словарей загружена.
        - Кнопка с классом .add-button присутствует в DOM.

    Действие:
        - Прокрутка к кнопке, если она не в зоне видимости.
        - Проверка видимости кнопки.

    Ожидаемый результат:
        - Кнопка создания нового словаря видима на странице.
    """
    add_button = dictionaries_page.locator(".add-button")
    add_button.scroll_into_view_if_needed()
    expect(add_button).to_be_visible(timeout=5000)


def test_load_new_vocabulary_button_is_displayed(dictionaries_page):
    """
    Проверяет, что кнопка загрузки словаря из JSON-файла отображается на странице.

    Предусловия:
        - Страница списка словарей загружена.
        - Кнопка с классом .load-button присутствует в DOM.

    Действие:
        - Прокрутка к кнопке, если она не в зоне видимости.
        - Проверка видимости кнопки.

    Ожидаемый результат:
        - Кнопка загрузки словаря видима на странице.
    """
    load_button = dictionaries_page.locator(".load-button")
    load_button.scroll_into_view_if_needed()
    expect(load_button).to_be_visible(timeout=5000)


def test_vocabularies_cards_are_displayed(dictionaries_page):
    """
    Проверяет, что после создания словаря через API на странице отображается карточка словаря.

    Предусловия:
        - Страница списка словарей загружена.
        - Словарей в списке может не быть.

    Действие:
        - Создание тестового словаря через POST-запрос к /vocabulary.
        - Открытие бокового меню и переход на страницу списка словарей.
        - Ожидание появления карточки словаря (.vocabulary-card).
        - Проверка видимости первой карточки.

    Ожидаемый результат:
        - Карточка словаря появляется на странице и видима.
    """
    menu_toggle = dictionaries_page.locator(".menu-toggle")
    menu_toggle.scroll_into_view_if_needed()
    menu_toggle.click(force=True)

    dictionaries_page.wait_for_selector(".sidebar.open", state="visible", timeout=5000)

    dict_menu = dictionaries_page.locator("[data-page='dictionaries']")
    dict_menu.scroll_into_view_if_needed()
    dict_menu.click(force=True)

    dictionaries_page.wait_for_selector(
        ".vocabulary-card", state="visible", timeout=10000
    )

    first_card = dictionaries_page.locator(".vocabulary-card").first
    expect(first_card).to_be_visible()


def test_empty_vocabularies_list_message_is_displayed(empty_dictionaries_page):
    """
    Проверяет, что при отсутствии словарей на странице отображается сообщение
    "У вас пока нет словарей. Создайте первый!".

    Предусловия:
        - Страница списка словарей загружена.
        - В базе данных нет ни одного словаря (очищено перед тестом).

    Действие:
        - Поиск элемента с текстом "У вас пока нет словарей. Создайте первый!".
        - Проверка его видимости.

    Ожидаемый результат:
        - Сообщение о пустом списке словарей видимо на странице.
    """
    empty_message = empty_dictionaries_page.locator(
        "text=У вас пока нет словарей. Создайте первый!"
    )
    expect(empty_message).to_be_visible(timeout=5000)
