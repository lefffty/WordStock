from playwright.sync_api import Page, expect


class VocabularyListPage:
    """
    Класс, представляющий страницу со списком всех словарей.
    Предоставляет методы для проверки отображения заголовка, кнопок, карточек словарей
    и сообщения о пустом списке.
    """

    def __init__(self, page: Page):
        self._page = page
        self._header = page.locator("#page-dictionaries h1")
        self._add_btn = page.locator(".add-button")
        self._load_btn = page.locator(".load-button")
        self._vocabularies_cards = page.locator(".vocabulary-card")
        self._empty_message = page.locator("#empty-list-message")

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
        expect(self._add_btn).to_be_visible()

    def check_load_btn_is_visible(self):
        """
        Проверяет, что кнопка загрузки словаря из JSON-файла отображается на странице.

        Предусловия:
            - Страница списка словарей загружена.

        Ожидаемый результат:
            - Кнопка с классом .load-button видима.
        """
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
