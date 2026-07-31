from playwright.sync_api import Page


class VocabularyLoadWindow:
    def __init__(self, page: Page):
        self._page = page

        self._modal_window = page.locator(".swal2-modal")
        self._confirm_btn = page.locator(".swal2-confirm")

    def confirm(self):
        self._confirm_btn.click(force=True)
        from tests.ui.pages.vocabulary_list import VocabularyListPage

        return VocabularyListPage(self._page)
