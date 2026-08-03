from tests.ui.components.pages.vocabulary_detail import VocabularyDetailPage


class TestVocabularyPageUIElements:
    def test_back_button_is_displayed(self, vocabulary_without_entries_page):
        """
        Проверяет, что кнопка возврата (стрелка влево) отображается на странице словаря.

        Предусловия:
            - Открыта страница словаря без записей.
            - Кнопка возврата должна присутствовать в DOM.

        Действие:
            - Ожидание появления кнопки с классом ".back-button".
            - Проверка её видимости.

        Ожидаемый результат:
            - Кнопка возврата видима на странице.
        """
        vocabulary_page = VocabularyDetailPage(vocabulary_without_entries_page)
        vocabulary_page.check_back_btn_is_visible()

    def test_delete_vocabulary_button_is_displayed(
        self, vocabulary_without_entries_page
    ):
        """
        Проверяет, что кнопка удаления словаря (корзина) отображается на странице.

        Предусловия:
            - Открыта страница словаря без записей.
            - Кнопка удаления должна присутствовать в DOM.

        Действие:
            - Ожидание появления кнопки с классом ".delete-button".
            - Проверка её видимости.

        Ожидаемый результат:
            - Кнопка удаления видима на странице.
        """
        vocabulary_page = VocabularyDetailPage(vocabulary_without_entries_page)
        vocabulary_page.check_delete_btn_is_visible()

    def test_add_entry_button_is_displayed(self, vocabulary_without_entries_page):
        """
        Проверяет, что кнопка «Добавить слово» отображается на странице словаря.

        Предусловия:
            - Открыта страница словаря без записей.
            - Кнопка добавления должна присутствовать в DOM.

        Действие:
            - Ожидание появления кнопки с классом ".add-entry-button".
            - Проверка её видимости.

        Ожидаемый результат:
            - Кнопка «Добавить слово» видима на странице.
        """
        vocabulary_page = VocabularyDetailPage(vocabulary_without_entries_page)
        vocabulary_page.check_add_entry_btn_is_visible()

    def test_start_dictation_button_is_not_displayed_for_vocabulary_without_entries(
        self,
        vocabulary_without_entries_page,
    ):
        """
        Проверяет, что кнопка «Диктант» НЕ отображается для словаря без записей.

        Предусловия:
            - Открыта страница словаря без записей.
            - Кнопка диктанта должна отсутствовать в DOM или быть скрыта.

        Действие:
            - Поиск кнопки с классом ".dictation-button".
            - Проверка, что она не видима.

        Ожидаемый результат:
            - Кнопка «Диктант» скрыта, так как в словаре нет слов для проверки.
        """
        vocabulary_page = VocabularyDetailPage(vocabulary_without_entries_page)
        vocabulary_page.check_dictation_btn_is_not_visible()

    def test_import_button_is_displayed(self, vocabulary_without_entries_page):
        """
        Проверяет, что кнопка «Импорт» отображается на странице словаря.

        Предусловия:
            - Открыта страница словаря без записей.
            - Кнопка импорта должна присутствовать в DOM.

        Действие:
            - Ожидание появления кнопки с классом ".import-button".
            - Проверка её видимости.

        Ожидаемый результат:
            - Кнопка «Импорт» видима на странице.
        """
        vocabulary_page = VocabularyDetailPage(vocabulary_without_entries_page)
        vocabulary_page.check_import_btn_is_visible()

    def test_start_dictation_button_is_displayed_for_vocabulary_with_entries(
        self,
        vocabulary_with_entries_and_dictations_page,
    ):
        """
        Проверяет, что кнопка «Диктант» отображается для словаря с записями.

        Предусловия:
            - Открыта страница словаря с записями.
            - В словаре есть хотя бы одна пара слово-перевод.

        Действие:
            - Поиск кнопки с классом ".dictation-button".
            - Проверка её видимости.

        Ожидаемый результат:
            - Кнопка «Диктант» видима, так как есть слова для проверки.
        """
        vocabulary_page = VocabularyDetailPage(
            vocabulary_with_entries_and_dictations_page
        )
        vocabulary_page.check_dictation_btn_is_visible()

    def test_export_button_is_displayed(self, vocabulary_without_entries_page):
        vocabulary_page = VocabularyDetailPage(vocabulary_without_entries_page)
        vocabulary_page.check_export_btn_is_visible()
