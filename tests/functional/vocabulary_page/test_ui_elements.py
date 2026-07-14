from playwright.sync_api import expect

from tests.conftest import vocabulary_without_entries_page, vocabulary_with_entries_page


def test_back_button_is_displayed(vocabulary_without_entries_page):
    """
    Проверяет, что кнопка возврата (стрелка влево) отображается на странице словаря.

    Предусловия:
        - Открыта страница словаря без записей.
        - Кнопка возврата должна присутствовать в DOM.

    Действие:
        - Ожидание появления кнопки с классом ".back-button".
        - Проверка её видимости.

    Ожидаемый результат:
        - Кнопка возврата видима на странице.
    """
    vocabulary_without_entries_page.wait_for_selector(
        ".back-button", timeout=15000, state="visible"
    )
    back_btn = vocabulary_without_entries_page.locator(".back-button")
    expect(back_btn).to_be_visible()


def test_delete_vocabulary_button_is_displayed(vocabulary_without_entries_page):
    """
    Проверяет, что кнопка удаления словаря (корзина) отображается на странице.

    Предусловия:
        - Открыта страница словаря без записей.
        - Кнопка удаления должна присутствовать в DOM.

    Действие:
        - Ожидание появления кнопки с классом ".delete-button".
        - Проверка её видимости.

    Ожидаемый результат:
        - Кнопка удаления видима на странице.
    """
    vocabulary_without_entries_page.wait_for_selector(
        ".delete-button", timeout=15000, state="visible"
    )
    delete_btn = vocabulary_without_entries_page.locator(".delete-button")
    expect(delete_btn).to_be_visible()


def test_add_entry_button_is_displayed(vocabulary_without_entries_page):
    """
    Проверяет, что кнопка «Добавить слово» отображается на странице словаря.

    Предусловия:
        - Открыта страница словаря без записей.
        - Кнопка добавления должна присутствовать в DOM.

    Действие:
        - Ожидание появления кнопки с классом ".add-entry-button".
        - Проверка её видимости.

    Ожидаемый результат:
        - Кнопка «Добавить слово» видима на странице.
    """
    vocabulary_without_entries_page.wait_for_selector(
        ".add-entry-button", timeout=15000, state="visible"
    )
    add_entry_btn = vocabulary_without_entries_page.locator(".add-entry-button")
    expect(add_entry_btn).to_be_visible()


def test_start_dictation_button_is_not_displayed_for_vocabulary_without_entries(
    vocabulary_without_entries_page,
):
    """
    Проверяет, что кнопка «Диктант» НЕ отображается для словаря без записей.

    Предусловия:
        - Открыта страница словаря без записей.
        - Кнопка диктанта должна отсутствовать в DOM или быть скрыта.

    Действие:
        - Поиск кнопки с классом ".dictation-button".
        - Проверка, что она не видима.

    Ожидаемый результат:
        - Кнопка «Диктант» скрыта, так как в словаре нет слов для проверки.
    """
    dict_btn = vocabulary_without_entries_page.locator(".dictation-button")
    expect(dict_btn).not_to_be_visible()


def test_import_button_is_displayed(vocabulary_without_entries_page):
    """
    Проверяет, что кнопка «Импорт» отображается на странице словаря.

    Предусловия:
        - Открыта страница словаря без записей.
        - Кнопка импорта должна присутствовать в DOM.

    Действие:
        - Ожидание появления кнопки с классом ".import-button".
        - Проверка её видимости.

    Ожидаемый результат:
        - Кнопка «Импорт» видима на странице.
    """
    vocabulary_without_entries_page.wait_for_selector(
        ".import-button", timeout=15000, state="visible"
    )
    import_btn = vocabulary_without_entries_page.locator(".import-button")
    expect(import_btn).to_be_visible()


def test_start_dictation_button_is_displayed_for_vocabulary_with_entries(
    vocabulary_with_entries_page,
):
    """
    Проверяет, что кнопка «Диктант» отображается для словаря с записями.

    Предусловия:
        - Открыта страница словаря с записями.
        - В словаре есть хотя бы одна пара слово-перевод.

    Действие:
        - Поиск кнопки с классом ".dictation-button".
        - Проверка её видимости.

    Ожидаемый результат:
        - Кнопка «Диктант» видима, так как есть слова для проверки.
    """
    dict_btn = vocabulary_with_entries_page.locator(".dictation-button")
    expect(dict_btn).to_be_visible()
