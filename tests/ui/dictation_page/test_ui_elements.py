from tests.ui.components.pages.dictation import DictationPage


class TestDictationPageUIElements:
    def test_header_and_help_text_are_displayed(
        self, vocabulary_with_entries_dictation_page
    ):
        """
        Проверяет, что на странице диктанта отображаются заголовок и вспомогательный текст.

        Предусловия:
            - Открыта страница диктанта для словаря с записями (фикстура vocabulary_with_entries_dictation_page).
            - Заголовок и параграф присутствуют в DOM.

        Действие:
            - Поиск элемента h3 (заголовок "Диктант").
            - Поиск второго параграфа (текст "Введите перевод для каждого слова:").
            - Проверка их текстового содержимого.

        Ожидаемый результат:
            - Заголовок содержит "Диктант".
            - Второй параграф содержит "Введите перевод для каждого слова:".
        """
        dictation_page = DictationPage(vocabulary_with_entries_dictation_page)
        dictation_page.check_header_text("Диктант (Слово → Перевод)")
        dictation_page.check_help_text("Введите перевод для каждого слова:")

    def test_number_of_input_fields_is_correct(
        self, vocabulary_with_entries_dictation_page
    ):
        """
        Проверяет, что количество полей ввода соответствует количеству слов в словаре.

        Предусловия:
            - Открыта страница диктанта для словаря с одной записью.
            - В таблице присутствуют строки с классом .dictation-row.

        Действие:
            - Подсчёт строк с классом .dictation-row.

        Ожидаемый результат:
            - Количество строк равно 1 (соответствует количеству слов в фикстуре).
        """
        dictation_page = DictationPage(vocabulary_with_entries_dictation_page)
        dictation_page.check_number_of_input_fields(1)

    def test_submit_dictation_button_is_displayed(
        self, vocabulary_with_entries_dictation_page
    ):
        """
        Проверяет, что кнопка отправки диктанта отображается на странице.

        Предусловия:
            - Открыта страница диктанта.
            - Кнопка с id="btn-submit" присутствует в DOM.

        Действие:
            - Поиск кнопки #btn-submit.
            - Проверка её видимости.

        Ожидаемый результат:
            - Кнопка видима на странице.
        """
        dictation_page = DictationPage(vocabulary_with_entries_dictation_page)
        dictation_page.check_submit_btn_is_visible()

    def test_table_header_is_correct(self, vocabulary_with_entries_dictation_page):
        """
        Проверяет, что заголовки столбцов таблицы диктанта соответствуют ожидаемым.

        Предусловия:
            - Открыта страница диктанта.
            - В DOM присутствует строка заголовка с id="dictation-entries-header-row".

        Действие:
            - Поиск всех элементов <th> внутри строки заголовка.
            - Проверка текста первого и второго заголовков.

        Ожидаемый результат:
            - Первый заголовок равен "Слово".
            - Второй заголовок равен "Ваш ответ".
        """
        dictation_page = DictationPage(vocabulary_with_entries_dictation_page)
        dictation_page.check_table_header_data_is_correct("Слово", "Ваш ответ")

    def test_back_button_is_displayed(self, vocabulary_with_entries_dictation_page):
        """
        Проверяет, что кнопка возврата на страницу словаря отображается на странице диктанта.

        Предусловия:
            - Открыта страница диктанта.
            - Кнопка с id="back-btn" присутствует в DOM.

        Действие:
            - Поиск кнопки #back-btn.
            - Проверка её видимости.

        Ожидаемый результат:
            - Кнопка возврата видима на странице.
        """
        dictation_page = DictationPage(vocabulary_with_entries_dictation_page)
        dictation_page.check_back_btn_is_visible()
