from playwright.sync_api import expect

from tests.conftest import dictionaries_page


def test_vocabulary_card_contains_valid_data(dictionaries_page):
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
    dictionaries_page.wait_for_selector(
        ".vocabulary-card", timeout=10000, state="visible"
    )
    card = dictionaries_page.locator(".vocabulary-card").first
    expect(card).to_be_visible()
    header = card.locator("h3")
    p = card.locator("p").first

    expect(header).to_be_visible()
    expect(p).to_be_visible()

    expect(header).to_have_text("test vocabulary")
    expect(p).to_have_text(" Слов: 0")
