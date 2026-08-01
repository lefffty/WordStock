from tests.ui.components.pages.dictation import DictationPage


class TestDictationPageUserInteraction:
    def test_back_button_redirects_to_vocabulary_detail_page(
        self,
        vocabulary_with_entries_dictation_page,
    ):
        """
        Проверяет, что клик по кнопке возврата (стрелка влево) возвращает пользователя
        на страницу деталей словаря, а не на список словарей.

        Предусловия:
            - Открыта страница диктанта.
            - Кнопка #back-btn видима.

        Действие:
            - Клик по #back-btn.

        Ожидаемый результат:
            - Страница деталей словаря загружена (элемент #vocab-name виден).
            - Название словаря соответствует ожидаемому ("test vocabulary name").
        """
        dictation_page = DictationPage(vocabulary_with_entries_dictation_page)
        vocabulary_page = dictation_page.go_back()
        vocabulary_page.check_vocabulary_name("test vocabulary name")

    def test_clicking_back_button_does_not_increase_dictation_results_count(
        self,
        vocabulary_with_entries_dictation_page,
    ):
        """
        Проверяет, что возврат на страницу словаря без завершения диктанта
        не создаёт новую запись в истории диктантов.

        Предусловия:
            - Открыта страница диктанта.
            - В истории диктантов изначально нет записей (или есть, но мы проверяем, что количество не изменилось).

        Действие:
            - Клик по #back-btn без ввода ответов.

        Ожидаемый результат:
            - После возврата на страницу словаря количество строк с классом .vocab-dictation-row равно 0.
        """
        dictation_page = DictationPage(vocabulary_with_entries_dictation_page)
        vocabulary_page = dictation_page.go_back()
        vocabulary_page.check_dictations_count(1)

    def test_finish_dictation_shows_results(
        self, vocabulary_with_entries_dictation_page
    ):
        """
        Проверяет, что после заполнения всех полей и нажатия «Завершить диктант»
        появляется модальное окно с результатами.

        Предусловия:
            - Открыта страница диктанта.
            - В словаре есть хотя бы одно слово.

        Действие:
            - Ввод правильного перевода в первое поле.
            - Клик по кнопке #btn-submit.

        Ожидаемый результат:
            - Появляется модальное окно с классом .swal2-modal.
            - Окно не пустое (содержит результаты).
        """
        dictation_page = DictationPage(vocabulary_with_entries_dictation_page)
        dictation_page.fill_answer(0, "слово")
        modal_window = dictation_page.submit()
        modal_window.check_report_window()
        modal_window.confirm()

    def test_dictation_modal_contains_correct_summary(
        self,
        vocabulary_with_entries_dictation_page,
    ):
        """
        Проверяет, что модальное окно результатов диктанта содержит правильную фразу
        с количеством правильных ответов.

        Предусловия:
            - Открыта страница диктанта.
            - В словаре одно слово.

        Действие:
            - Ввод правильного перевода.
            - Завершение диктанта.

        Ожидаемый результат:
            - Модальное окно содержит текст "Правильных ответов: 1 из 1".
        """
        dictation_page = DictationPage(vocabulary_with_entries_dictation_page)
        dictation_page.fill_answer(0, "Слово")
        modal_window = dictation_page.submit()
        modal_window.check_report_window("Правильных ответов: 1 из 1")

    def test_dictation_count_increases_after_successful_submission(
        self,
        vocabulary_with_entries_dictation_page,
    ):
        """
        Проверяет, что после успешного завершения диктанта количество записей
        в истории диктантов увеличивается на 1.

        Предусловия:
            - Открыта страница диктанта.
            - В словаре есть хотя бы одно слово.
            - Изначально в истории диктантов есть одна запись (из фикстуры).

        Действие:
            - Ввод правильного перевода.
            - Завершение диктанта.
            - Закрытие модального окна по кнопке OK.

        Ожидаемый результат:
            - Количество строк с классом .vocab-dictation-row становится 2 (было 1).
        """
        dictation_page = DictationPage(vocabulary_with_entries_dictation_page)
        dictation_page.fill_answer(0, "слово")
        modal_window = dictation_page.submit()
        vocabulary_page = modal_window.confirm()
        vocabulary_page.check_dictations_count(2)

    def test_dictation_all_correct_results_are_saved(
        self,
        vocabulary_with_entries_dictation_page,
    ):
        """
        Проверяет, что при правильно введённых переводах диктант сохраняется
        с количеством правильных ответов = 1 (100%).

        Предусловия:
            - Открыта страница диктанта.
            - В словаре одно слово с переводом "слово".

        Действие:
            - Ввод правильного перевода.
            - Завершение диктанта.
            - Закрытие модального окна по кнопке OK.

        Ожидаемый результат:
            - В истории диктантов появляется вторая запись (первая уже была из фикстуры).
            - Новая запись имеет правильное ID (2), n_correct = 1, дата не пуста, процент = 100%.
        """
        dictation_page = DictationPage(vocabulary_with_entries_dictation_page)
        dictation_page.fill_answer(0, "слово")
        modal_window = dictation_page.submit()
        vocabulary_page = modal_window.confirm()
        vocabulary_page.check_nth_dictation_data(
            1, "2", "1", "100%", "слово -> перевод"
        )

    def test_dictation_all_incorrect_results_are_saved(
        self,
        vocabulary_with_entries_dictation_page,
    ):
        """
        Проверяет, что при неправильно введённых переводах диктант сохраняется
        с количеством правильных ответов = 0 (0%).

        Предусловия:
            - Открыта страница диктанта.
            - В словаре одно слово с переводом "слово".

        Действие:
            - Ввод неправильного перевода ("сло").
            - Завершение диктанта.
            - Закрытие модального окна по кнопке OK.

        Ожидаемый результат:
            - В истории диктантов появляется вторая запись.
            - Новая запись имеет n_correct = 0, процент = 0%.
        """
        dictation_page = DictationPage(vocabulary_with_entries_dictation_page)
        dictation_page.fill_answer(0, "сло")
        modal_window = dictation_page.submit()
        vocabulary_page = modal_window.confirm()
        vocabulary_page.check_dictations_count(2)
        vocabulary_page.check_nth_dictation_data(1, "2", "0", "0%", "слово -> перевод")

    def test_dictation_all_empty_fields_are_saved_as_incorrect(
        self,
        vocabulary_with_entries_dictation_page,
    ):
        """
        Проверяет, что при попытке завершить диктант с пустыми полями ввода
        результаты сохраняются как 0 правильных ответов (0%).

        Предусловия:
            - Открыта страница диктанта.
            - В словаре есть одно слово.

        Действие:
            - Клик по кнопке #btn-submit без заполнения полей.

        Ожидаемый результат:
            - Модальное окно появляется.
            - В отчёте указано "Правильных ответов: 0 из 1".
        """
        dictation_page = DictationPage(vocabulary_with_entries_dictation_page)
        modal_window = dictation_page.submit()
        modal_window.check_report_window("Правильных ответов: 0 из 1")

    def test_dictation_input_fields_are_cleared_after_return(
        self,
        vocabulary_with_entries_dictation_page,
    ):
        """
        Проверяет, что после прохождения диктанта и возврата на страницу словаря,
        повторный вход в диктант показывает пустые поля ввода (предыдущие ответы не сохраняются).

        Предусловия:
            - Открыта страница диктанта.
            - В словаре есть хотя бы одно слово.

        Действие:
            - Заполнение поля ввода переводом.
            - Завершение диктанта.
            - Закрытие модального окна результатов.
            - Ожидание загрузки страницы деталей словаря.
            - Клик по кнопке «Диктант» для повторного открытия.
            - Ожидание появления формы диктанта.

        Ожидаемый результат:
            - Поля ввода пусты (не содержат ранее введённого текста).
        """
        dictation_page = DictationPage(vocabulary_with_entries_dictation_page)
        dictation_page.fill_answer(0, "Слово")
        modal_window = dictation_page.submit()
        vocabulary_page = modal_window.confirm()
        direction_modal = vocabulary_page.start_dictation()
        direction_modal.select_option("word_to_translation")
        dictation_page = direction_modal.confirm()
        dictation_page.check_input_field_is_empty(0)
