from playwright.sync_api import Page, expect

from tests.ui.components.forms.create_vocabulary import VocabularyCreateForm
from tests.ui.components.windows.vocabulary import VocabularyLoadWindow
from tests.ui.components.pages.home import HomePage


class VocabularyListPage:
    """
    Класс, представляющий страницу со списком всех словарей.
    Предоставляет методы для проверки отображения заголовка, кнопок, карточек словарей
    и сообщения о пустом списке.
    """

    def __init__(self, page: Page):
        self._page = page

        page.wait_for_timeout(timeout=250)

        self._header = page.locator("#page-dictionaries h1")
        self._add_btn = page.locator("#add-btn")
        self._load_btn = page.locator("#load-btn")
        self._search_field = page.locator("#vocabulary-search")
        self._vocabularies_cards = page.locator(".vocabulary-card:not([style*='display: none'])")
        self._empty_message = page.locator("#empty-list-message")
        self._menu_toggle = page.locator(".menu-toggle")
        self._home_menu = page.locator('[data-page="home"]')

    def check_header_text(self, text: str):
        """
        Проверяет, что заголовок страницы списка словарей содержит ожидаемый текст.

        Аргументы:
            text (str): Ожидаемый текст заголовка (например, "Мои словари").

        Предусловия:
            - Страница списка словарей загружена.

        Ожидаемый результат:
            - Заголовок видим и содержит указанный текст.
        """
        expect(self._header).to_have_text(text, timeout=5000)

    def check_add_btn_is_visible(self):
        """
        Проверяет, что кнопка создания нового словаря отображается на странице.

        Предусловия:
            - Страница списка словарей загружена.

        Ожидаемый результат:
            - Кнопка с классом .add-button видима.
        """
        self._add_btn.scroll_into_view_if_needed()
        expect(self._add_btn).to_be_visible()

    def check_header_is_visible(self):
        expect(self._header).to_be_visible()

    def check_load_btn_is_visible(self):
        """
        Проверяет, что кнопка загрузки словаря из JSON-файла отображается на странице.

        Предусловия:
            - Страница списка словарей загружена.

        Ожидаемый результат:
            - Кнопка с классом .load-button видима.
        """
        self._add_btn.scroll_into_view_if_needed()
        expect(self._load_btn).to_be_visible()

    def check_nth_card_to_be_visible(self, index: int):
        """
        Проверяет, что карточка словаря с указанным индексом видима на странице.

        Аргументы:
            index (int): Индекс карточки (начиная с 0).

        Предусловия:
            - На странице присутствует хотя бы одна карточка словаря.
            - Индекс не выходит за пределы количества карточек.

        Ожидаемый результат:
            - Карточка с указанным индексом видима.
        """
        card = self._vocabularies_cards.nth(index)
        expect(card).to_be_visible()

    def check_empty_message_is_visible(self):
        """
        Проверяет, что сообщение о пустом списке словарей отображается на странице.

        Предусловия:
            - В базе данных нет ни одного словаря.

        Ожидаемый результат:
            - Сообщение с id="empty-list-message" видимо.
        """
        expect(self._empty_message).to_be_visible()

    def check_search_field_is_visible(self):
        expect(self._search_field).to_be_visible()

    def check_nth_card_data(self, index: int, header_text: str, text: str):
        """
        Проверяет, что карточка словаря с указанным индексом содержит ожидаемые данные:
        название словаря (в заголовке h3) и количество слов (в первом параграфе).

        Аргументы:
            index (int): Индекс карточки (начиная с 0).
            header_text (str): Ожидаемый текст заголовка (название словаря).
            text (str): Ожидаемый текст первого параграфа (например, "Слов: 5").

        Предусловия:
            - На странице присутствует карточка с указанным индексом.
            - Карточка видима.

        Ожидаемый результат:
            - Заголовок и параграф видимы.
            - Текст заголовка соответствует header_text.
            - Текст параграфа соответствует text.
        """
        card = self._vocabularies_cards.nth(index)
        header = card.locator("h3")
        paragraph = card.locator("p").first

        expect(header).to_be_visible()
        expect(paragraph).to_be_visible()

        expect(header).to_have_text(header_text)
        expect(paragraph).to_have_text(text)

    def get_cards_count(self):
        return self._vocabularies_cards.count()

    def check_cards_count(self, count: int):
        expect(self._vocabularies_cards).to_have_count(count)

    def load_vocabulary(
        self, file_path: str | None = None
    ) -> VocabularyLoadWindow | None:
        expect(self._load_btn).to_be_visible()
        self._load_btn.scroll_into_view_if_needed()

        with self._page.expect_file_chooser() as fc_info:
            self._load_btn.click(force=True)

        if file_path:
            file_chooser = fc_info.value
            file_chooser.set_files(file_path)
            return VocabularyLoadWindow(self._page)
        return None

    def add_vocabulary(self):
        self._add_btn.scroll_into_view_if_needed()
        self._add_btn.click(force=True)
        return VocabularyCreateForm(self._page)

    def go_to_home_page(self):
        self._menu_toggle.scroll_into_view_if_needed()
        self._menu_toggle.click(force=True)
        self._menu_toggle.wait_for(timeout=5000)
        self._home_menu.scroll_into_view_if_needed()
        self._home_menu.wait_for(timeout=10000, state="visible")
        self._home_menu.click(force=True)
        return HomePage(self._page)

    def filter(self, search_value: str):
        self._search_field.fill(search_value)
        self._search_field.blur()
        self._page.wait_for_timeout(timeout=2000)
