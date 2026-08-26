from tests.ui.components.pages.vocabulary_list import VocabularyListPage


class TestVocabulariesListPageUIElements:
    def test_header_is_displayed(self, dictionaries_page):
        """
        Проверяет, что на странице со списком словарей отображается заголовок "Мои словари".

        Предусловия:
            - Страница списка словарей загружена.
            - Заголовок должен присутствовать в DOM.

        Действие:
            - Поиск элемента h1 внутри контейнера #page-dictionaries.
            - Проверка текста заголовка.

        Ожидаемый результат:
            - Заголовок "Мои словари" виден и содержит правильный текст.
        """
        list_page = VocabularyListPage(dictionaries_page)
        list_page.check_header_text("Мои словари")

    def test_create_new_vocabulary_button_is_displayed(self, dictionaries_page):
        """
        Проверяет, что кнопка создания нового словаря отображается на странице.

        Предусловия:
            - Страница списка словарей загружена.
            - Кнопка с классом .add-button присутствует в DOM.

        Действие:
            - Прокрутка к кнопке, если она не в зоне видимости.
            - Проверка видимости кнопки.

        Ожидаемый результат:
            - Кнопка создания нового словаря видима на странице.
        """
        list_page = VocabularyListPage(dictionaries_page)
        list_page.check_add_btn_is_visible()

    def test_load_new_vocabulary_button_is_displayed(self, dictionaries_page):
        """
        Проверяет, что кнопка загрузки словаря из JSON-файла отображается на странице.

        Предусловия:
            - Страница списка словарей загружена.
            - Кнопка с классом .load-button присутствует в DOM.

        Действие:
            - Прокрутка к кнопке, если она не в зоне видимости.
            - Проверка видимости кнопки.

        Ожидаемый результат:
            - Кнопка загрузки словаря видима на странице.
        """
        list_page = VocabularyListPage(dictionaries_page)
        list_page.check_load_btn_is_visible()

    def test_vocabularies_cards_are_displayed(self, dictionaries_page):
        """
        Проверяет, что после создания словаря через API на странице отображается карточка словаря.

        Предусловия:
            - Страница списка словарей загружена.
            - Словарей в списке может не быть.

        Действие:
            - Создание тестового словаря через POST-запрос к /vocabulary.
            - Открытие бокового меню и переход на страницу списка словарей.
            - Ожидание появления карточки словаря (.vocabulary-card).
            - Проверка видимости первой карточки.

        Ожидаемый результат:
            - Карточка словаря появляется на странице и видима.
        """
        list_page = VocabularyListPage(dictionaries_page)
        list_page.check_nth_card_to_be_visible(0)

    def test_empty_vocabularies_list_message_is_displayed(
        self, empty_dictionaries_page
    ):
        """
        Проверяет, что при отсутствии словарей на странице отображается сообщение
        "У вас пока нет словарей. Создайте первый!".

        Предусловия:
            - Страница списка словарей загружена.
            - В базе данных нет ни одного словаря (очищено перед тестом).

        Действие:
            - Поиск элемента с текстом "У вас пока нет словарей. Создайте первый!".
            - Проверка его видимости.

        Ожидаемый результат:
            - Сообщение о пустом списке словарей видимо на странице.
        """
        list_page = VocabularyListPage(empty_dictionaries_page)
        list_page.check_empty_message_is_visible()

    def test_search_field_is_displayed(self, dictionaries_page):
        list_page = VocabularyListPage(dictionaries_page)
        list_page.check_search_field_is_visible()
