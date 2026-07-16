from playwright.sync_api import expect

from tests.conftest import (
    vocabulary_without_entries_page,
    vocabulary_with_entries_page as vocabulary_with_entries_and_dictations_page,
)


def test_header_with_vocabulary_name_is_displayed_on_vocabulary_detail_page(
    vocabulary_with_entries_and_dictations_page,
):
    """
    Проверяет, что на странице деталей словаря отображается заголовок с его названием.

    Предусловия:
        - Открыта страница словаря с записями.
        - Заголовок с классом #vocab-title присутствует в DOM.

    Действие:
        - Поиск элемента #vocab-title.
        - Проверка, что его текст соответствует имени словаря "test vocabulary name".

    Ожидаемый результат:
        - Заголовок содержит правильное имя словаря.
    """
    name_header = vocabulary_with_entries_and_dictations_page.locator("#vocab-title")
    expect(name_header).to_have_text("test vocabulary name")


def test_created_at_field_is_displayed_on_vocabulary_detail_page(
    vocabulary_with_entries_and_dictations_page,
):
    """
    Проверяет, что на странице деталей словаря отображается дата создания (не пустая).

    Предусловия:
        - Открыта страница словаря с записями.
        - Поле с классом #vocab-created-at присутствует в DOM.

    Действие:
        - Поиск элемента #vocab-created-at.
        - Проверка, что его текст не пустой.

    Ожидаемый результат:
        - Дата создания отображается и не является пустой строкой.
    """
    created_at = vocabulary_with_entries_and_dictations_page.locator(
        "#vocab-created-at"
    )
    expect(created_at).not_to_be_empty()


def test_words_count_is_displayed_on_vocabulary_detail_page(
    vocabulary_with_entries_and_dictations_page,
):
    """
    Проверяет, что на странице деталей словаря отображается количество слов (не пустое).

    Предусловия:
        - Открыта страница словаря с записями.
        - Поле с классом #vocab-words-count присутствует в DOM.

    Действие:
        - Поиск элемента #vocab-words-count.
        - Проверка, что его текст не пустой.

    Ожидаемый результат:
        - Количество слов отображается и не является пустой строкой.
    """
    words_count = vocabulary_with_entries_and_dictations_page.locator(
        "#vocab-words-count"
    )
    expect(words_count).not_to_be_empty()


def test_entries_count_displayed_on_vocabulary_detail_page_is_valid(
    vocabulary_with_entries_and_dictations_page,
):
    """
    Проверяет, что отображаемое количество слов соответствует фактическому числу записей.

    Предусловия:
        - Открыта страница словаря с одной записью.
        - Поле #vocab-words-count отображает количество слов.

    Действие:
        - Поиск элемента #vocab-words-count.
        - Проверка, что его текст равен "Количество слов: 1".

    Ожидаемый результат:
        - Отображаемое количество слов равно 1 (соответствует созданной записи).
    """
    words_count = vocabulary_with_entries_and_dictations_page.locator(
        "#vocab-words-count"
    )
    expect(words_count).to_have_text("Количество слов: 1")


def test_entries_rows_are_displayed_for_vocabulary_with_entries_on_vocabulary_detail_page(
    vocabulary_with_entries_and_dictations_page,
):
    """
    Проверяет, что для словаря с записями в таблице отображаются строки записей.

    Предусловия:
        - Открыта страница словаря с одной записью.
        - В DOM присутствуют строки с классом #vocab-entry-row.

    Действие:
        - Поиск всех элементов #vocab-entry-row.
        - Проверка, что список не пустой.

    Ожидаемый результат:
        - В таблице записей есть хотя бы одна строка.
    """
    entries_rows = vocabulary_with_entries_and_dictations_page.locator(
        ".vocab-entry-row"
    )
    expect(entries_rows).not_to_be_empty()


def test_entries_rows_count_is_valid_for_vocabulary_with_entries_on_vocabulary_detail_page(
    vocabulary_with_entries_and_dictations_page,
):
    """
    Проверяет, что количество строк в таблице записей соответствует количеству записей.

    Предусловия:
        - Открыта страница словаря с одной записью.
        - В DOM присутствуют строки с классом #vocab-entry-row.

    Действие:
        - Подсчёт элементов #vocab-entry-row.
        - Проверка, что их количество равно 1.

    Ожидаемый результат:
        - В таблице ровно одна строка (соответствует созданной записи).
    """
    entries_rows = vocabulary_with_entries_and_dictations_page.locator(
        ".vocab-entry-row"
    )
    expect(entries_rows).to_have_count(1)


def test_entries_count_empty_message_is_displayed_for_vocabulary_without_entries_on_vocabulary_detail_page(
    vocabulary_without_entries_page,
):
    """
    Проверяет, что для словаря без записей отображается сообщение об отсутствии слов.

    Предусловия:
        - Открыта страница словаря без записей.
        - В DOM присутствует сообщение с id #vocab-no-entries-message.

    Действие:
        - Проверка, что строки записей отсутствуют (count = 0).
        - Поиск сообщения #vocab-no-entries-message.
        - Проверка текста сообщения.

    Ожидаемый результат:
        - Таблица записей пуста.
        - Отображается сообщение "В этом словаре нет слов."
    """
    entries_rows = vocabulary_without_entries_page.locator(".vocab-entry-row")
    expect(entries_rows).to_have_count(0)

    empty_message = vocabulary_without_entries_page.locator("#vocab-no-entries-message")
    expect(empty_message).to_have_text("В этом словаре нет слов.")


def test_entries_table_has_correct_columns_names(
    vocabulary_with_entries_and_dictations_page,
):
    """
    Проверяет, что таблица записей (entries) содержит правильные заголовки столбцов.

    Предусловия:
        - Открыта страница словаря с записями.
        - В DOM присутствует таблица записей с заголовком #vocab-entries-table-header-row.

    Действие:
        - Поиск всех элементов <th> внутри строки заголовка.
        - Проверка текста каждого заголовка по порядку.

    Ожидаемый результат:
        - Первый заголовок равен "Слово".
        - Второй заголовок равен "Перевод".
        - Третий заголовок равен "Действия".
    """
    header_id = "#vocab-entries-table-header-row"
    headers = vocabulary_with_entries_and_dictations_page.locator(f"{header_id} th")
    expect(headers.nth(0)).to_have_text("Слово")
    expect(headers.nth(1)).to_have_text("Перевод")
    expect(headers.nth(2)).to_have_text("Действия")


def test_dictations_table_has_correct_columns_names(
    vocabulary_with_entries_and_dictations_page,
):
    """
    Проверяет, что таблица диктантов (dictations) содержит правильные заголовки столбцов.

    Предусловия:
        - Открыта страница словаря с диктантами.
        - В DOM присутствует таблица диктантов с заголовком #vocab-dictations-table-header-row.

    Действие:
        - Поиск всех элементов <th> внутри строки заголовка.
        - Проверка текста каждого заголовка по порядку.

    Ожидаемый результат:
        - Первый заголовок равен "ID".
        - Второй заголовок равен "Правильных ответов".
        - Третий заголовок равен "Дата прохождения".
        - Четвёртый заголовок равен "% правильных".
    """
    header_id = "#vocab-dictations-table-header-row"
    headers = vocabulary_with_entries_and_dictations_page.locator(f"{header_id} th")
    expect(headers.nth(0)).to_have_text("ID")
    expect(headers.nth(1)).to_have_text("Правильных ответов")
    expect(headers.nth(2)).to_have_text("Дата прохождения")
    expect(headers.nth(3)).to_have_text("% правильных")


def test_dictations_is_displayed_for_vocabulary_with_dictations_on_vocabulary_detail_page(
    vocabulary_with_entries_and_dictations_page,
):
    """
    Проверяет, что для словаря с диктантами в таблице отображаются строки диктантов.

    Предусловия:
        - Открыта страница словаря с одним диктантом.
        - В DOM присутствуют строки с классом #vocab-dictation-row.

    Действие:
        - Поиск элементов #vocab-dictation-row.
        - Проверка, что список не пустой и содержит ровно одну строку.

    Ожидаемый результат:
        - В таблице диктантов есть одна строка.
    """
    dictations = vocabulary_with_entries_and_dictations_page.locator(
        ".vocab-dictation-row"
    )
    expect(dictations).not_to_be_empty()
    expect(dictations).to_have_count(1)


def test_dictations_are_empty_message_is_displayed_for_vocabulary_without_dictations_on_vocabulary_detail_page(
    vocabulary_without_entries_page,
):
    """
    Проверяет, что для словаря без диктантов отображается сообщение об их отсутствии.

    Предусловия:
        - Открыта страница словаря без диктантов.
        - В DOM присутствует сообщение с id #vocab-no-dictations-message.

    Действие:
        - Поиск сообщения #vocab-no-dictations-message.
        - Проверка, что оно видимо и содержит правильный текст.

    Ожидаемый результат:
        - Отображается сообщение "Диктантов по этому словарю пока нет."
    """
    dictations = vocabulary_without_entries_page.locator("#vocab-no-dictations-message")
    expect(dictations).not_to_be_empty()
    expect(dictations).to_have_text("Диктантов по этому словарю пока нет.")


def test_entries_table_has_correct_rows_data_for_vocabulary_with_entries_on_vocabulary_detail_page(
    vocabulary_with_entries_and_dictations_page,
):
    """
    Проверяет, что первая строка таблицы записей содержит корректные данные для словаря с записями.

    Предусловия:
        - Открыта страница словаря с одной записью (слово "word" с переводом "слово").
        - В DOM присутствуют строки с идентификатором #vocab-entry-row.

    Действие:
        - Поиск первой строки таблицы записей.
        - Получение всех ячеек (td) в этой строке.
        - Проверка текста в первой и второй ячейках.

    Ожидаемый результат:
        - Первая ячейка содержит текст "word".
        - Вторая ячейка содержит текст "слово".
    """
    rows_id = ".vocab-entry-row"
    first_row = vocabulary_with_entries_and_dictations_page.locator(rows_id).first
    columns = first_row.locator("td")
    expect(columns.nth(0)).to_have_text("word")
    expect(columns.nth(1)).to_have_text("слово")


def test_dictations_table_has_correct_rows_data_for_vocabulary_with_dictations_on_vocabulary_detail_page(
    vocabulary_with_entries_and_dictations_page,
):
    """
    Проверяет, что первая строка таблицы диктантов содержит корректные данные для словаря с диктантами.

    Предусловия:
        - Открыта страница словаря с одним диктантом (ID=1, правильных ответов=1, процент=100%).
        - В DOM присутствуют строки с идентификатором #vocab-dictation-row.

    Действие:
        - Поиск первой строки таблицы диктантов.
        - Получение всех ячеек (td) в этой строке.
        - Проверка текста в первой, второй и четвёртой ячейках (третья ячейка — дата, её не проверяем).

    Ожидаемый результат:
        - Первая ячейка содержит текст "1".
        - Вторая ячейка содержит текст "1".
        - Четвёртая ячейка содержит текст "100%".
    """
    rows_id = ".vocab-dictation-row"
    first_row = vocabulary_with_entries_and_dictations_page.locator(rows_id).first
    columns = first_row.locator("td")
    expect(columns.nth(0)).to_have_text("1")
    expect(columns.nth(1)).to_have_text("1")
    expect(columns.nth(3)).to_have_text("100%")
