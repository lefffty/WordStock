from playwright.sync_api import Page, expect


class VocabularyCreateForm:
    def __init__(self, page: Page):
        self._page = page

        page.wait_for_timeout(
            timeout=250,
        )

        self._form = page.locator("#add-vocabulary-form")
        self._input_field = self._form.locator("#vocabulary-name")
        self._submit_btn = self._form.locator(".btn-submit")
        self._cancel_btn = self._form.locator(".btn-cancel")

    def check_form_is_visible(self):
        expect(self._form).to_be_visible()

    def check_input_field_is_visible(self):
        expect(self._input_field).to_be_visible()

    def check_submit_btn_is_visible(self):
        expect(self._submit_btn).to_be_visible()

    def check_cancel_btn_is_visible(self):
        expect(self._cancel_btn).to_be_visible()

    def submit(self):
        self._submit_btn.click(force=True)
        from tests.ui.components.pages.vocabulary_list import VocabularyListPage

        return VocabularyListPage(self._page)

    def close(self):
        self._cancel_btn.click(force=True)
        from tests.ui.components.pages.vocabulary_list import VocabularyListPage

        return VocabularyListPage(self._page)

    def fill(self, text: str):
        self._input_field.fill(text)
