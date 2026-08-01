from playwright.sync_api import Page, expect

from tests.ui.components.pages.vocabulary_detail import VocabularyDetailPage


class DictationResultsModal:
    """
    Класс, представляющий модальное окно с результатами прохождения диктанта.
    Позволяет проверить содержимое окна и закрыть его, переходя на страницу словаря.
    """

    def __init__(self, page: Page):
        self._page = page
        self._modal_window = page.locator(".swal2-modal")
        self._confirm_btn = page.locator(".swal2-confirm")

    def check_report_window(self, text: str | None = None):
        """
        Проверяет, что модальное окно результатов видимо и содержит ожидаемый текст.

        Аргументы:
            text (str | None): Опциональный текст, который должен присутствовать в окне.
                Если указан, проверяется его наличие.

        Предусловия:
            - Модальное окно должно быть открыто.

        Ожидаемый результат:
            - Модальное окно видимо и не пустое.
            - Если передан text, он содержится в окне.
        """
        self._modal_window.wait_for(timeout=15000, state="visible")
        expect(self._modal_window).to_be_visible()
        expect(self._modal_window).not_to_be_empty()
        if text:
            expect(self._modal_window).to_contain_text(text)

    def confirm(self):
        """
        Закрывает модальное окно результатов по кнопке «OK» и возвращает страницу словаря.

        Возвращает:
            VocabularyDetailPage: Объект страницы деталей словаря после закрытия модалки.
        """
        self._modal_window.wait_for(timeout=15000, state="visible")
        self._confirm_btn.click(force=True)
        self._modal_window.wait_for(timeout=15000, state="hidden")
        self._page.wait_for_timeout(500)
        return VocabularyDetailPage(self._page)
