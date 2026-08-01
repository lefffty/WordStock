from tests.ui.components.pages.vocabulary_detail import VocabularyDetailPage


class TestVocabularyDetailPageInformation:
    def test_header_with_vocabulary_name_is_displayed_on_vocabulary_detail_page(
        self,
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
        vocabulary_page = VocabularyDetailPage(
            vocabulary_with_entries_and_dictations_page
        )
        vocabulary_page.check_vocabulary_name("test vocabulary name")

    def test_created_at_field_is_displayed_on_vocabulary_detail_page(
        self,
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
        vocabulary_page = VocabularyDetailPage(
            vocabulary_with_entries_and_dictations_page
        )
        vocabulary_page.check_created_at_field_is_not_empty()

    def test_words_count_is_displayed_on_vocabulary_detail_page(
        self,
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
        vocabulary_page = VocabularyDetailPage(
            vocabulary_with_entries_and_dictations_page
        )
        vocabulary_page.check_words_count_is_not_empty()

    def test_entries_count_displayed_on_vocabulary_detail_page_is_valid(
        self,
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
        vocabulary_page = VocabularyDetailPage(
            vocabulary_with_entries_and_dictations_page
        )
        vocabulary_page.check_words_count_to_have_text("Количество слов: 1")

    def test_entries_rows_are_displayed_for_vocabulary_with_entries_on_vocabulary_detail_page(
        self,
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
        vocabulary_page = VocabularyDetailPage(
            vocabulary_with_entries_and_dictations_page
        )
        vocabulary_page.check_entries_count(1)

    def test_entries_count_empty_message_is_displayed_for_vocabulary_without_entries_on_vocabulary_detail_page(
        self,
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
        vocabulary_page = VocabularyDetailPage(vocabulary_without_entries_page)
        vocabulary_page.check_entries_count(0)
        vocabulary_page.check_no_entries_message_text("В этом словаре нет слов.")

    def test_entries_table_has_correct_columns_names(
        self,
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
        vocabulary_page = VocabularyDetailPage(
            vocabulary_with_entries_and_dictations_page
        )
        vocabulary_page.check_entries_header_data()

    def test_dictations_table_has_correct_columns_names(
        self,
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
        vocabulary_page = VocabularyDetailPage(
            vocabulary_with_entries_and_dictations_page
        )
        vocabulary_page.check_dictations_header_data()

    def test_dictations_is_displayed_for_vocabulary_with_dictations_on_vocabulary_detail_page(
        self,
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
        vocabulary_page = VocabularyDetailPage(
            vocabulary_with_entries_and_dictations_page
        )
        vocabulary_page.check_dictations_count(1)

    def test_dictations_are_empty_message_is_displayed_for_vocabulary_without_dictations_on_vocabulary_detail_page(
        self,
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
        vocabulary_page = VocabularyDetailPage(vocabulary_without_entries_page)
        vocabulary_page.check_no_dictations_message_text(
            "Диктантов по этому словарю пока нет."
        )

    def test_entries_table_has_correct_rows_data_for_vocabulary_with_entries_on_vocabulary_detail_page(
        self,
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
        vocabulary_page = VocabularyDetailPage(
            vocabulary_with_entries_and_dictations_page
        )
        vocabulary_page.check_nth_entry_data(0, "word", "слово")

    def test_dictations_table_has_correct_rows_data_for_vocabulary_with_dictations_on_vocabulary_detail_page(
        self,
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
        vocabulary_page = VocabularyDetailPage(
            vocabulary_with_entries_and_dictations_page
        )
        vocabulary_page.check_nth_dictation_data(
            0, "1", "1", "100%", "слово -> перевод"
        )
