from playwright.sync_api import Page, expect

from tests.ui.pages.dictation_modal import DictationResultsModal


class DictationPage:
    """
    Класс, представляющий страницу активного диктанта.
    Предоставляет методы для взаимодействия с формой диктанта: ввод ответов,
    отправка, возврат на страницу словаря и проверка состояния полей.
    """

    def __init__(self, page: Page):
        self._page = page
        self._back_btn = page.locator("#back-btn")
        self._submit_btn = page.locator("#btn-submit")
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
        from tests.ui.pages.vocabulary_detail import VocabularyDetailPage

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
