from playwright.sync_api import Page


class DirectionModal:
    """
    Класс, представляющий модальное окно выбора направления диктанта (слово → перевод или перевод → слово).
    Позволяет выбрать направление и подтвердить переход на страницу диктанта.
    """

    def __init__(self, page: Page):
        self._page = page
        self._modal_window = page.locator(".swal2-modal")
        self._modal_window.wait_for(timeout=15000, state="visible")

        self._input_field = page.locator(".swal2-select")
        self._input_field.wait_for(timeout=15000, state="visible")

        self._confirm_btn = page.locator(".swal2-confirm")

    def select_option(self, option: str):
        """
        Выбирает направление диктанта из выпадающего списка.

        Аргументы:
            option (str): Значение опции для выбора (например, "word_to_translation").
        """
        self._page.wait_for_timeout(500)
        self._input_field.select_option(option, force=True)

    def confirm(self):
        """
        Подтверждает выбор направления и открывает страницу диктанта.

        Возвращает:
            DictationPage: Объект страницы диктанта.
        """
        from tests.ui.components.pages.dictation import DictationPage

        self._confirm_btn.click(force=True)
        self._modal_window.wait_for(timeout=15000, state="hidden")
        return DictationPage(self._page)
