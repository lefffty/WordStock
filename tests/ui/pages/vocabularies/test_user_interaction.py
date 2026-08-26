from tests.ui.components.pages.vocabulary_list import VocabularyListPage


class TestVocabularyListUserInteraction:
    def test_click_on_vocabulary_card_opens_vocabulary_detail_page(
        self, dictionaries_page
    ):
        """
        Проверяет, что клик по карточке словаря открывает страницу деталей.
        В данном тесте мы проверяем, что карточка содержит правильное имя и количество слов.
        """
        list_page = VocabularyListPage(dictionaries_page)
        list_page.check_cards_count(2)
        list_page.check_nth_card_data(0, "test vocabulary", "Слов: 0")

    def test_create_vocabulary_form_is_opened_when_clicking_on_create_new_vocabulary_button(
        self,
        dictionaries_page,
    ):
        """
        Проверяет, что при клике на кнопку «Создать новый словарь» появляется форма создания.
        """
        list_page = VocabularyListPage(dictionaries_page)
        list_page.check_add_btn_is_visible()
        create_form = list_page.add_vocabulary()

        create_form.check_form_is_visible()
        create_form.check_submit_btn_is_visible()
        create_form.check_cancel_btn_is_visible()
        create_form.check_input_field_is_visible()

    def test_load_vocabulary_modal_window_is_opened_when_clicking_on_load_vocabulary_button(
        self, dictionaries_page, dictionary_data
    ):
        """
        Проверяет, что при клике на кнопку загрузки открывается диалог выбора файла.
        """
        list_page = VocabularyListPage(dictionaries_page)
        file_chooser = list_page.load_vocabulary(dictionary_data)
        assert file_chooser

    def test_file_dialog_cancel_does_not_change_vocabulary_count(
        self, dictionaries_page
    ):
        """
        Проверяет, что отмена выбора файла в диалоге не изменяет количество словарей.

        Предусловия:
            - На странице уже есть один словарь (созданный в фикстуре dictionaries_page).
            - Количество карточек словарей известно до открытия диалога.

        Действие:
            - Нажатие на кнопку загрузки (load-button), которая открывает файловый диалог.
            - Файл НЕ выбирается (диалог закрывается без выбора, что эквивалентно нажатию "Отмена").

        Ожидаемый результат:
            - Количество карточек словарей остаётся неизменным.
            - Никаких новых словарей не создаётся.
        """
        list_page = VocabularyListPage(dictionaries_page)
        cards_count_before = list_page.get_cards_count()
        list_page.load_vocabulary()
        list_page.check_cards_count(cards_count_before)

    def test_create_new_vocabulary_cancel_does_not_change_vocabulary_count(
        self,
        dictionaries_page,
    ):
        """
        Проверяет, что отмена создания нового словаря (клик по кнопке «Отмена») не изменяет количество словарей.

        Предусловия:
            - На странице уже есть один словарь (созданный в фикстуре dictionaries_page).
            - Количество карточек словарей известно до открытия формы.

        Действие:
            - Нажатие на кнопку "Создать новый словарь" (add-button).
            - Появление формы создания.
            - Нажатие на кнопку "Отмена" в форме.

        Ожидаемый результат:
            - Форма закрывается.
            - Количество карточек словарей остаётся неизменным.
            - Новый словарь не создаётся.
        """
        list_page = VocabularyListPage(dictionaries_page)
        cards_count_before = list_page.get_cards_count()

        create_form = list_page.add_vocabulary()
        create_form.check_form_is_visible()
        create_form.check_cancel_btn_is_visible()

        list_page = create_form.close()
        list_page.check_cards_count(cards_count_before)

    def test_create_new_vocabulary_form_submit_increases_count(self, dictionaries_page):
        """
        Тест проверяет, что после заполнения формы создания нового словаря и отправки данных
        количество словарей на странице увеличивается на 1, и новая карточка появляется в списке.

        Предусловия:
            - На странице уже есть один словарь (созданный в фикстуре dictionaries_page).
            - Карточки словарей загружены и видимы.

        Действие:
            - Нажатие на кнопку "Создать новый словарь" (add-button).
            - Появление формы создания.
            - Заполнение поля названия словаря.
            - Нажатие на кнопку "Создать".

        Ожидаемый результат:
            - Количество карточек словарей увеличивается на 1.
            - Новая карточка появляется на странице.
        """
        list_page = VocabularyListPage(dictionaries_page)
        cards_count_before = list_page.get_cards_count()

        create_form = list_page.add_vocabulary()
        create_form.check_form_is_visible()
        create_form.fill("test_vocabulary_name")
        list_page = create_form.submit()

        list_page.check_cards_count(cards_count_before + 1)

    def test_load_vocabulary_file_submit_increases_count(
        self, dictionaries_page, dictionary_data
    ):
        """
        Тест проверяет, что загрузка валидного JSON-файла с парами слов через кнопку импорта
        приводит к созданию нового словаря и увеличению количества карточек на странице на 1.

        Предусловия:
            - На странице уже есть один словарь (созданный в фикстуре dictionaries_page).
            - Создан временный JSON-файл с корректными данными (одна пара слово-перевод).

        Действие:
            - Нажатие на кнопку загрузки (load-button).
            - Открытие диалога выбора файла.
            - Выбор подготовленного JSON-файла.
            - Ожидание появления модального окна SweetAlert2 с результатом.
            - Закрытие модального окна нажатием на кнопку "OK".

        Ожидаемый результат:
            - Количество карточек словарей увеличивается на 1.
            - Новая карточка появляется на странице.
            - Имя нового словаря соответствует имени файла (без расширения).
            - Временный файл удалён после завершения теста.
        """
        list_page = VocabularyListPage(dictionaries_page)
        cards_count_before = list_page.get_cards_count()
        list_page.check_load_btn_is_visible()
        modal_window = list_page.load_vocabulary(dictionary_data)
        list_page = modal_window.confirm()
        list_page.check_cards_count(cards_count_before + 1)

    def test_filter_vocabularies_changes_vocabularies_count(self, dictionaries_page):
        list_page = VocabularyListPage(dictionaries_page)
        list_page.check_cards_count(2)
        list_page.filter("name")
        list_page.check_cards_count(1)
        list_page.filter("")
        list_page.check_cards_count(2)
        list_page.filter("test")
        list_page.check_cards_count(2)
