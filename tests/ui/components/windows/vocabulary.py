from playwright.sync_api import Page, expect


class VocabularyLoadWindow:
    def __init__(self, page: Page):
        self._page = page

        self._modal_window = page.locator(".swal2-modal")
        self._confirm_btn = page.locator(".swal2-confirm")

    def confirm(self):
        self._confirm_btn.click(force=True)
        from tests.ui.components.pages.vocabulary_list import VocabularyListPage

        return VocabularyListPage(self._page)


class VocabularyImportWindow:
    def __init__(self, page: Page):
        self._page = page

        self._modal_window = page.locator(".swal2-modal")
        self._modal_window.wait_for(
            timeout=15000,
            state="visible",
        )

        self._confirm_btn = page.locator(".swal2-confirm")
        self._report_title = page.locator(".swal2-title")
        self._report_text = page.locator(".swal2-html-container")

    def check_modal_window_is_visible(self):
        expect(self._modal_window).to_be_visible()

    def check_report_text(self, title: str, text: str):
        expect(self._report_title).to_have_text(title)
        expect(self._report_text).to_have_text(text)

    def confirm(self):
        self._confirm_btn.click()
        from tests.ui.components.pages.vocabulary_detail import VocabularyDetailPage

        return VocabularyDetailPage(self._page)


class VocabularyExportWindow:
    def __init__(self, page: Page):
        self._page = page

        self._modal_window = page.locator(".swal2-modal")
        self._confirm_btn = page.locator(".swal2-confirm")
        self._cancel_btn = page.locator(".swal2-cancel")
        self._input_field = page.locator(".swal2-select")

    def check_modal_window_is_visible(self):
        expect(self._modal_window).to_be_visible()

    def select_option(self, option: str):
        self._page.wait_for_timeout(500)
        self._input_field.select_option(option, force=True)

    def confirm(self):
        self._confirm_btn.click(force=True)
        return VocabularyExportResponseWindow(self._page)

    def cancel(self):
        self._cancel_btn.click(force=True)
        from tests.ui.components.pages.vocabulary_detail import VocabularyDetailPage

        return VocabularyDetailPage(self._page)


class VocabularyExportResponseWindow:
    def __init__(self, page: Page):
        self._page = page

        self._modal_window = page.locator(".swal2-window")
        self._window_title = page.locator(".swal2-title")
        self._window_text = page.locator(".swal2-html-container")
        self._window_footer = page.locator(".swal2-footer")
        self._confirm_btn = page.locator(".swal2-confirm")

    def check_response_is_ok(self):
        expect(self._window_title).to_have_text("Экспорт выполнен")
        expect(self._window_text).to_have_text("Экспорт успешно выполнен")
        expect(self._window_footer).not_to_be_empty()

    def check_modal_window_is_not_visible(self):
        expect(self._modal_window).not_to_be_visible()

    def confirm(self):
        self._confirm_btn.click(force=True)
        from tests.ui.components.pages.vocabulary_detail import VocabularyDetailPage

        return VocabularyDetailPage(self._page)


class VocabularyDeleteWindow:
    def __init__(self, page: Page):
        self._page = page
        self._modal_window = page.locator(".swal2-modal")
        self._confirm_btn = page.locator(".swal2-confirm")
        self._cancel_btn = page.locator(".swal2-cancel")

    def check_modal_window_is_visible(self):
        self._modal_window.wait_for(timeout=15000, state="visible")
        expect(self._modal_window).to_be_visible()

    def confirm(self):
        self._confirm_btn.click(force=True)
        from tests.ui.components.pages.vocabulary_list import VocabularyListPage

        return VocabularyListPage(self._page)

    def cancel(self):
        self._cancel_btn.click(force=True)
        from tests.ui.components.pages.vocabulary_detail import VocabularyDetailPage

        return VocabularyDetailPage(self._page)


class VocabularyEntryDeleteWindow:
    def __init__(self, page: Page):
        self._page = page

        self._modal_window = page.locator(".swal2-modal")
        self._confirm_btn = page.locator(".swal2-confirm")
        self._cancel_btn = page.locator(".swal2-cancel")

    def check_modal_window_is_visible(self):
        self._modal_window.wait_for(timeout=15000, state="visible")
        expect(self._modal_window).to_be_visible()

    def confirm(self):
        self._confirm_btn.click(force=True)
        from tests.ui.components.pages.vocabulary_detail import VocabularyDetailPage

        return VocabularyDetailPage(self._page)

    def cancel(self):
        self._cancel_btn.click(force=True)
        from tests.ui.components.pages.vocabulary_detail import VocabularyDetailPage

        return VocabularyDetailPage(self._page)


class VocabularyEntryAddWindow:
    def __init__(self, page: Page):
        self._page = page
        self._form = page.locator("#add-entry-form")
        self._form.wait_for(timeout=15000, state="visible")
        self._new_word_field = self._form.locator("#new-word-input")
        self._new_translation_field = self._form.locator("#new-translation-input")
        self._cancel_btn = self._form.locator("#cancel-entry-btn")
        self._save_btn = self._form.locator("#save-entry-btn")

    def check_form_is_visible(self):
        self._form.wait_for(timeout=15000, state="visible")
        expect(self._form).to_be_visible()

    def check_new_word_field_is_visible(self):
        self._new_word_field.wait_for(timeout=15000, state="visible")
        expect(self._new_word_field).to_be_visible()

    def check_new_translation_field_is_visible(self):
        self._new_translation_field.wait_for(timeout=15000, state="visible")
        expect(self._new_translation_field).to_be_visible()

    def check_cancel_btn_is_visible(self):
        self._cancel_btn.wait_for(timeout=15000, state="visible")
        expect(self._save_btn).to_be_visible()

    def check_save_btn_is_visible(self):
        self._save_btn.wait_for(timeout=15000, state="visible")
        expect(self._save_btn).to_be_visible()

    def cancel(self):
        self._cancel_btn.click(force=True)
        from tests.ui.components.pages.vocabulary_detail import VocabularyDetailPage

        return VocabularyDetailPage(self._page)

    def confirm(self):
        self._save_btn.click(force=True)
        from tests.ui.components.pages.vocabulary_detail import VocabularyDetailPage

        return VocabularyDetailPage(self._page)

    def fill(self, word: str, translation: str):
        self._new_word_field.fill(word)
        self._new_translation_field.fill(translation)
