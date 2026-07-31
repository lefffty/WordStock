from playwright.sync_api import Page, expect

from tests.ui.windows.direction import DirectionModal


class VocabularyDetailPage:
    """
    Класс, представляющий страницу деталей словаря.
    Содержит методы для проверки информации о словаре, запуска диктанта и проверки истории диктантов.
    """

    def __init__(self, page: Page):
        self._page = page
        self._vocab_name = page.locator("#vocab-name")
        self._created_at = page.locator("#vocab-created-at")
        self._words_count = page.locator("#vocab-words-count")
        self._entries_header = page.locator("#vocab-entries-table-header-row th")
        self._entries_rows = page.locator(".vocab-entry-row")
        self._dictations_header = page.locator("#vocab-dictations-table-header-row th")
        self._no_entries_message = page.locator("#vocab-no-entries-message")
        self._no_dictations_message = page.locator("#vocab-no-dictations-message")
        self._back_btn = page.locator("#back-btn")
        self._delete_btn = page.locator("#delete-btn")
        self._add_entry_btn = page.locator("#add-entry-btn")
        self._dictation_btn = page.locator("#dictation-btn")
        self._import_btn = page.locator("#import-btn")
        self._dictation_results = page.locator(".vocab-dictation-row")
        self._dictation_start_btn = page.locator("#dictation-btn")

    def check_back_btn_is_visible(self):
        self._back_btn.wait_for(timeout=15000, state="visible")
        self._back_btn.scroll_into_view_if_needed()
        expect(self._back_btn).to_be_visible()

    def check_delete_btn_is_visible(self):
        self._delete_btn.wait_for(timeout=15000, state="visible")
        self._delete_btn.scroll_into_view_if_needed()
        expect(self._delete_btn).to_be_visible()

    def check_add_entry_btn_is_visible(self):
        self._add_entry_btn.wait_for(timeout=15000, state="visible")
        self._add_entry_btn.scroll_into_view_if_needed()
        expect(self._add_entry_btn).to_be_visible()

    def check_dictation_btn_is_visible(self):
        self._dictation_btn.wait_for(timeout=15000, state="visible")
        self._dictation_btn.scroll_into_view_if_needed()
        expect(self._dictation_btn).to_be_visible()

    def check_dictation_btn_is_not_visible(self):
        expect(self._dictation_btn).not_to_be_visible()

    def check_created_at_field_is_not_empty(self):
        expect(self._created_at).not_to_be_empty()

    def check_import_btn_is_visible(self):
        self._import_btn.wait_for(timeout=15000, state="visible")
        self._import_btn.scroll_into_view_if_needed()
        expect(self._import_btn).to_be_visible()

    def check_words_count_is_not_empty(self):
        expect(self._words_count).not_to_be_empty()

    def check_words_count_to_have_text(self, text: int):
        expect(self._words_count).to_have_text(text)

    def check_entries_count(self, count: int):
        expect(self._entries_rows).to_have_count(count)

    def check_no_entries_message_text(self, text: str):
        expect(self._no_entries_message).to_have_text(text)

    def check_no_dictations_message_text(self, text: str):
        expect(self._no_dictations_message).to_have_text(text)

    def check_entries_header_data(self):
        expect(self._entries_header.nth(0)).to_have_text("Слово")
        expect(self._entries_header.nth(1)).to_have_text("Перевод")
        expect(self._entries_header.nth(2)).to_have_text("Действия")

    def check_dictations_header_data(self):
        expect(self._dictations_header.nth(0)).to_have_text("ID")
        expect(self._dictations_header.nth(1)).to_have_text("Правильных ответов")
        expect(self._dictations_header.nth(2)).to_have_text("Дата прохождения")
        expect(self._dictations_header.nth(3)).to_have_text("% правильных")
        expect(self._dictations_header.nth(4)).to_have_text("Направление")

    def check_vocabulary_name(self, text: str):
        """
        Проверяет, что название словаря соответствует ожидаемому.

        Аргументы:
            text (str): Ожидаемое название словаря.
        """
        expect(self._vocab_name).not_to_be_empty()
        expect(self._vocab_name).to_have_text(text)

    def check_dictations_count(self, count: int):
        """
        Проверяет количество строк в таблице истории диктантов.

        Аргументы:
            count (int): Ожидаемое количество записей.
        """
        expect(self._dictation_results).to_have_count(count)

    def start_dictation(self):
        """
        Начинает новый диктант: кликает по кнопке «Диктант» и открывает модальное окно выбора направления.

        Возвращает:
            DirectionModal: Объект модального окна выбора направления диктанта.
        """
        expect(self._dictation_start_btn).to_be_enabled(timeout=5000)
        self._dictation_start_btn.click(force=True)
        self._page.wait_for_selector(".swal2-modal", timeout=15000, state="visible")
        return DirectionModal(self._page)

    def check_nth_dictation_data(
        self,
        index: int,
        id: str,
        no_correct_answers: str,
        correct_answers_percentage: str,
        direction: str,
    ):
        """
        Проверяет данные конкретной строки в таблице диктантов.

        Аргументы:
            index (int): Индекс строки (начиная с 0).
            id (str): Ожидаемый идентификатор диктанта.
            no_correct_answers (str): Ожидаемое количество правильных ответов.
            correct_answers_percentage (str): Ожидаемый процент правильных ответов.
            direction (str): Ожидаемое направление диктанта.
        """
        cols = self._dictation_results.nth(index).locator("td")
        expect(cols.nth(0)).to_have_text(id)
        expect(cols.nth(1)).to_have_text(no_correct_answers)
        expect(cols.nth(3)).to_have_text(correct_answers_percentage)
        expect(cols.nth(4)).to_have_text(direction)

    def check_nth_entry_data(self, index: int, word: str, translation: str):
        entry = self._entries_rows.nth(index).locator("td")
        expect(entry.nth(0)).to_have_text(word)
        expect(entry.nth(1)).to_have_text(translation)
