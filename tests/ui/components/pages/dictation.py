from playwright.sync_api import Page, expect

from tests.ui.components.windows.dictation import DictationResultsModal


class DictationPage:
    """
    Класс, представляющий страницу активного диктанта.
    Предоставляет методы для взаимодействия с формой диктанта: ввод ответов,
    отправка, возврат на страницу словаря и проверка состояния полей.
    """

    def __init__(self, page: Page):
        self._page = page
        self._header = page.locator("h3")
        self._paragraphs = page.locator("p")
        self._back_btn = page.locator("#back-btn")
        self._submit_btn = page.locator("#btn-submit")
        self._entries_headers = page.locator("#dictation-entries-header-row th")
        self._input_field = page.locator(".dictation-input")

    def go_back(self):
        """
        Возвращает на страницу деталей словаря, кликая по кнопке «Назад».

        Предусловия:
            - Кнопка возврата видима на странице.

        Действие:
            - Клик по кнопке #back-btn.

        Ожидаемый результат:
            - Происходит переход на страницу VocabularyDetailPage,
              которая возвращается как объект для дальнейших действий.
        """
        from tests.ui.components.pages.vocabulary_detail import VocabularyDetailPage

        expect(self._back_btn).to_be_visible()
        self._back_btn.click(force=True)
        return VocabularyDetailPage(self._page)

    def fill_answer(self, index: int, answer: str):
        """
        Заполняет поле ввода для слова с указанным индексом.

        Аргументы:
            index (int): Порядковый номер поля ввода (начиная с 0).
            answer (str): Текст ответа, который нужно ввести.

        Предусловия:
            - Поле ввода с указанным индексом существует и видимо.

        Действие:
            - Заполняет соответствующее поле ввода переданным текстом.
        """
        self._input_field.nth(index).fill(answer)

    def submit(self):
        """
        Отправляет заполненную форму диктанта.

        Действие:
            - Клик по кнопке #btn-submit.

        Ожидаемый результат:
            - Открывается модальное окно с результатами диктанта,
              которое возвращается как объект DictationResultsModal.
        """
        self._submit_btn.click(force=True)
        return DictationResultsModal(self._page)

    def check_input_field_is_empty(self, index: int):
        """
        Проверяет, что поле ввода с указанным индексом пустое.

        Аргументы:
            index (int): Порядковый номер поля ввода (начиная с 0).

        Предусловия:
            - Поле ввода видимо на странице.

        Ожидаемый результат:
            - Поле ввода не содержит текста (пустое).
        """
        self._input_field.wait_for(
            timeout=15000,
            state="visible",
        )
        expect(self._input_field.nth(index)).to_be_empty()

    def check_submit_btn_is_visible(self):
        """
        Проверяет, что кнопка отправки диктанта (#btn-submit) видима на странице.

        Предусловия:
            - Страница диктанта загружена.
            - Кнопка отправки присутствует в DOM.

        Ожидаемый результат:
            - Кнопка отправки видима.
        """
        expect(self._submit_btn).to_be_visible()

    def check_back_btn_is_visible(self):
        """
        Проверяет, что кнопка возврата (#back-btn) видима на странице.

        Предусловия:
            - Страница диктанта загружена.
            - Кнопка возврата присутствует в DOM.

        Ожидаемый результат:
            - Кнопка возврата видима.
        """
        expect(self._back_btn).to_be_visible()

    def check_header_text(self, text: str):
        """
        Проверяет, что заголовок страницы диктанта (h3) содержит ожидаемый текст.

        Аргументы:
            text (str): Ожидаемый текст заголовка.

        Предусловия:
            - Страница диктанта загружена.
            - Заголовок присутствует в DOM.

        Ожидаемый результат:
            - Текст заголовка соответствует переданному.
        """
        expect(self._header).to_have_text(text)

    def check_help_text(self, text: str):
        """
        Проверяет, что вспомогательный текст страницы диктанта содержит ожидаемый текст.

        Аргументы:
            text (str): Ожидаемый текст вспомогательной надписи.

        Предусловия:
            - Страница диктанта загружена.
            - Вспомогательный текст присутствует в DOM.

        Ожидаемый результат:
            - Текст соответствует переданному.
        """
        expect(self._paragraphs.nth(1)).to_have_text(text)

    def check_number_of_input_fields(self, count: int):
        """
        Проверяет, что количество полей ввода (.dictation-input) соответствует ожидаемому числу.

        Аргументы:
            count (int): Ожидаемое количество полей ввода.

        Предусловия:
            - Страница диктанта загружена.
            - Поля ввода присутствуют в DOM.

        Ожидаемый результат:
            - Количество полей ввода равно переданному значению.
        """
        expect(self._input_field).to_have_count(count)

    def check_table_header_data_is_correct(
        self, first_column_text: str, second_column_text: str
    ):
        """
        Проверяет, что заголовки столбцов таблицы диктанта содержат ожидаемые тексты.

        Аргументы:
            first_column_text (str): Ожидаемый текст первого заголовка (например, "Слово").
            second_column_text (str): Ожидаемый текст второго заголовка (например, "Ваш ответ").

        Предусловия:
            - Страница диктанта загружена.
            - Заголовки столбцов присутствуют в DOM.

        Ожидаемый результат:
            - Текст первого заголовка соответствует first_column_text.
            - Текст второго заголовка соответствует second_column_text.
        """
        expect(self._entries_headers.nth(0)).to_have_text(first_column_text)
        expect(self._entries_headers.nth(1)).to_have_text(second_column_text)
