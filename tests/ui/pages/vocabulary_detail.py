from playwright.sync_api import Page, expect

from tests.ui.pages.direction_modal import DirectionModal


class VocabularyDetailPage:
    """
    Класс, представляющий страницу деталей словаря.
    Содержит методы для проверки информации о словаре, запуска диктанта и проверки истории диктантов.
    """

    def __init__(self, page: Page):
        self._page = page
        self._vocab_name = page.locator("#vocab-name")
        self._vocab_name.wait_for(timeout=15000, state="visible")

        self._dictation_results = page.locator(".vocab-dictation-row")
        self._dictation_start_btn = page.locator("#dictation-btn")
        self._dictation_start_btn.wait_for(timeout=15000, state="visible")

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

    def check_dictation_data(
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
