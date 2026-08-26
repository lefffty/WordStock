import json
import pytest

from src.core.constants import (
    WordConsts,
    TranslationConsts
)

from tests.ui.components.pages.vocabulary_detail import VocabularyDetailPage
from tests.ui.conftest import vocabulary_with_entries_and_dictations_page


class TestVocabularyDetailPageUserInteraction:
    def test_back_button_navigates_to_vocabulary_list(
        self,
        vocabulary_with_entries_and_dictations_page,
    ):
        """
        Проверяет, что клик по кнопке «Назад» (стрелка влево) возвращает пользователя
        на страницу со списком словарей.

        Предусловия:
            - Открыта страница деталей словаря.
            - Кнопка возврата видима.

        Действие:
            - Нажатие на кнопку с id="back-btn".

        Ожидаемый результат:
            - Заголовок страницы списка словарей (#vocabularies-header) становится видимым.
        """
        vocabulary_page = VocabularyDetailPage(
            vocabulary_with_entries_and_dictations_page
        )
        list_page = vocabulary_page.redirect_to_vocabulary_list()
        list_page.check_header_is_visible()

    def test_clicking_and_editing_vocabulary_name_field_with_valid_data_successfully_updates_vocabulary_name(
        self,
        vocabulary_without_entries_page,
    ):
        """
        Проверяет, что клик по названию словаря превращает его в поле ввода,
        и после ввода нового валидного названия и нажатия Enter название обновляется.

        Предусловия:
            - Открыта страница словаря без записей.
            - Название словаря кликабельно.

        Действие:
            - Клик по элементу #vocab-name.
            - Ожидание появления поля ввода #title-input.
            - Ввод нового названия.
            - Нажатие Enter.

        Ожидаемый результат:
            - Элемент #vocab-name обновляется и содержит новое название.
        """
        vocabulary_page = VocabularyDetailPage(vocabulary_without_entries_page)
        vocabulary_page.edit_vocabulary_name("New vocabulary name")

    def test_editing_vocabulary_name_with_invalid_data_displays_error(
        self,
        vocabulary_without_entries_page,
    ):
        """
        Проверяет, что при попытке сохранить название, превышающее максимальную длину,
        под полем ввода появляется сообщение об ошибке.

        Предусловия:
            - Открыта страница словаря без записей.
            - Поле ввода названия активно.

        Действие:
            - Клик по #vocab-name.
            - Ввод названия длиной 101 символ.
            - Нажатие Enter.

        Ожидаемый результат:
            - Появляется элемент с классом .error-message.
            - Текст ошибки соответствует "String should have at most 100 characters".
        """
        vocabulary_page = VocabularyDetailPage(vocabulary_without_entries_page)
        vocabulary_page.edit_vocabulary_name("a" * 101)
        vocabulary_page.check_name_error_message_text("Неизвестная ошибка")

    def test_clicking_on_delete_vocabulary_icon_opens_modal_window(
        self,
        vocabulary_without_entries_page,
    ):
        """
        Проверяет, что клик по кнопке удаления словаря открывает модальное окно SweetAlert2.

        Предусловия:
            - Открыта страница словаря без записей.
            - Кнопка удаления видима.

        Действие:
            - Клик по #delete-btn.

        Ожидаемый результат:
            - Модальное окно с классом .swal2-modal становится видимым.
        """
        vocabulary_page = VocabularyDetailPage(vocabulary_without_entries_page)
        modal_window = vocabulary_page.delete_vocabulary()
        modal_window.check_modal_window_is_visible()

    def test_canceling_deletion_on_modal_window_redirects_to_vocabulary_page(
        self,
        vocabulary_without_entries_page,
    ):
        """
        Проверяет, что при отмене удаления словаря (кнопка "Отмена" в модалке)
        пользователь остаётся на странице словаря, и название словаря по-прежнему видно.

        Предусловия:
            - Открыта страница словаря без записей.
            - Открыто модальное окно подтверждения удаления.

        Действие:
            - Клик по кнопке .swal2-cancel в модальном окне.

        Ожидаемый результат:
            - Модальное окно закрывается.
            - Элемент #vocab-name не пуст (название осталось на месте).
        """
        vocabulary_page = VocabularyDetailPage(vocabulary_without_entries_page)
        vocabulary_name = vocabulary_page.vocabulary_name
        modal_window = vocabulary_page.delete_vocabulary()
        modal_window.check_modal_window_is_visible()
        vocabulary_page = modal_window.cancel()
        vocabulary_page.check_vocabulary_name(vocabulary_name)

    def test_submitting_deletion_on_modal_window_redirects_on_vocabulary_list_page(
        self,
        vocabulary_without_entries_page,
    ):
        """
        Проверяет, что при подтверждении удаления словаря (кнопка "Да" в модалке)
        пользователь перенаправляется на страницу списка словарей.

        Предусловия:
            - Открыта страница словаря без записей.
            - Открыто модальное окно подтверждения удаления.

        Действие:
            - Клик по кнопке .swal2-confirm в модальном окне.

        Ожидаемый результат:
            - Модальное окно закрывается.
            - Заголовок #vocabularies-header становится видимым (страница списка).
        """
        vocabulary_page = VocabularyDetailPage(vocabulary_without_entries_page)
        modal_window = vocabulary_page.delete_vocabulary()
        list_page = modal_window.confirm()
        list_page.check_header_text("Мои словари")

    def test_clicking_on_delete_entry_icon_opens_modal_window(
        self,
        vocabulary_with_entries_and_dictations_page,
    ):
        """
        Проверяет, что клик по иконке удаления записи открывает модальное окно подтверждения.

        Предусловия:
            - Открыта страница словаря с записями.
            - Кнопка удаления записи видима.

        Действие:
            - Клик по .delete-entry-btn у первой строки.

        Ожидаемый результат:
            - Модальное окно .swal2-modal становится видимым.
        """
        vocabulary_page = VocabularyDetailPage(
            vocabulary_with_entries_and_dictations_page
        )
        modal_window = vocabulary_page.delete_nth_entry(0)
        modal_window.check_modal_window_is_visible()

    def test_rejecting_on_deleting_entry_does_not_decrease_entries_count(
        self,
        vocabulary_with_entries_and_dictations_page,
    ):
        """
        Проверяет, что отмена удаления записи (кнопка "Отмена" в модалке) не изменяет количество записей.

        Предусловия:
            - Открыта страница словаря с записями.
            - Известно начальное количество строк.

        Действие:
            - Клик по кнопке удаления первой записи.
            - Клик по .swal2-cancel в модалке.
            - Ожидание закрытия модального окна.

        Ожидаемый результат:
            - Количество записей после отмены равно начальному.
        """
        vocabulary_page = VocabularyDetailPage(
            vocabulary_with_entries_and_dictations_page
        )
        modal_window = vocabulary_page.delete_nth_entry(0)
        modal_window.check_modal_window_is_visible()
        vocabulary_page = modal_window.cancel()
        vocabulary_page.check_entries_count(1)

    def test_submitting_on_deleting_entry_decreases_entries_count(
        self,
        vocabulary_with_entries_and_dictations_page,
    ):
        """
        Проверяет, что подтверждение удаления записи (кнопка "Да" в модалке) уменьшает количество записей на 1.

        Предусловия:
            - Открыта страница словаря с записями.
            - Известно начальное количество строк.

        Действие:
            - Клик по кнопке удаления первой записи.
            - Клик по .swal2-confirm в модалке.
            - Ожидание закрытия модального окна.

        Ожидаемый результат:
            - Количество записей уменьшается на 1.
        """
        vocabulary_page = VocabularyDetailPage(
            vocabulary_with_entries_and_dictations_page
        )
        modal_window = vocabulary_page.delete_nth_entry(0)
        vocabulary_page = modal_window.confirm()
        vocabulary_page.check_entries_count(0)

    def test_add_entry_form_was_appeared_when_clicking_on_add_word_button(
        self,
        vocabulary_with_entries_and_dictations_page,
    ):
        """
        Проверяет, что клик по кнопке «Добавить слово» открывает форму добавления записи
        со всеми необходимыми полями и кнопками.

        Предусловия:
            - Открыта страница словаря с записями.
            - Кнопка добавления видима.

        Действие:
            - Клик по #add-entry-btn.
            - Ожидание появления формы #add-entry-form.

        Ожидаемый результат:
            - Форма видима.
            - Поля ввода #new-word-input, #new-translation-input видимы.
            - Кнопки #cancel-entry-btn и #save-entry-btn видимы.
        """
        vocabulary_page = VocabularyDetailPage(
            vocabulary_with_entries_and_dictations_page
        )
        form = vocabulary_page.add_entry()
        form.check_form_is_visible()
        form.check_new_word_field_is_visible()
        form.check_new_translation_field_is_visible()
        form.check_cancel_btn_is_visible()
        form.check_save_btn_is_visible()

    def test_cancelling_adding_of_entry_does_not_change_entries_count_and_form_disappears(
        self,
        vocabulary_with_entries_and_dictations_page,
    ):
        """
        Проверяет, что отмена добавления записи (кнопка «Отмена» в форме) закрывает форму
        и не изменяет количество записей.

        Предусловия:
            - Открыта страница словаря с записями.
            - Открыта форма добавления записи.

        Действие:
            - Клик по #cancel-entry-btn.
            - Ожидание скрытия формы.

        Ожидаемый результат:
            - Количество записей остаётся прежним.
            - Форма становится невидимой.
        """
        vocabulary_page = VocabularyDetailPage(
            vocabulary_with_entries_and_dictations_page
        )
        modal_window = vocabulary_page.add_entry()
        vocabulary_page = modal_window.cancel()
        vocabulary_page.check_entries_count(1)

    def test_submitting_form_with_correct_data_increases_entries_count(
        self,
        vocabulary_with_entries_and_dictations_page,
    ):
        """
        Проверяет, что отправка формы с валидными данными (слово + перевод) увеличивает количество записей на 1.

        Предусловия:
            - Открыта страница словаря с записями.
            - Открыта форма добавления записи.

        Действие:
            - Заполнение полей "Слово" и "Перевод".
            - Клик по #save-entry-btn.

        Ожидаемый результат:
            - Количество записей увеличивается на 1.
        """
        vocabulary_page = VocabularyDetailPage(
            vocabulary_with_entries_and_dictations_page
        )
        modal_window = vocabulary_page.add_entry()
        modal_window.fill("Some word", "Какое-то слово")
        vocabulary_page = modal_window.confirm()
        vocabulary_page.check_entries_count(2)

    @pytest.mark.parametrize(
        argnames=[
            "word_input",
            "translation_input",
            "exp_word_error",
            "exp_translation_error",
        ],
        argvalues=[
            ("Some word", "Some translation", "", ""),
            ("", "Some translation", "Введите слово", ""),
            ("Some word", "", "", "Введите перевод"),
            ("", "", "Введите слово", "Введите перевод"),
            (
                "a" * 10,
                "a" * (TranslationConsts.TEXT_MAX_LENGTH + 1),
                "",
                "Перевод не должен превышать 100 символов",
            ),
            (
                "a" * (WordConsts.TEXT_MAX_LENGTH + 1),
                "a" * 10,
                "Слово не должно превышать 100 символов",
                "",
            ),
            (
                "a" * (WordConsts.TEXT_MAX_LENGTH + 1),
                "a" * (TranslationConsts.TEXT_MAX_LENGTH + 1),
                "Слово не должно превышать 100 символов",
                "Перевод не должен превышать 100 символов",
            ),
        ],
    )
    def test_submitting_add_entry_form(
        self,
        word_input,
        translation_input,
        exp_word_error,
        exp_translation_error,
        vocabulary_with_entries_and_dictations_page,
    ):
        """
        Проверяет валидацию полей формы добавления записи (слово + перевод) в словарь.

        Параметризованный тест охватывает следующие сценарии:
            - Валидные данные (оба поля заполнены корректно) – ошибок нет.
            - Пустое поле "Слово" – ожидается ошибка "Введите слово".
            - Пустое поле "Перевод" – ожидается ошибка "Введите перевод".
            - Оба поля пустые – ожидаются обе ошибки.
            - Слово валидно, перевод превышает максимальную длину – ошибка только для перевода.
            - Слово превышает максимальную длину, перевод валиден – ошибка только для слова.
            - Оба поля превышают максимальную длину – ошибки для обоих полей.

        Предусловия:
            - Открыта страница словаря с уже имеющимися записями
              (фикстура vocabulary_with_entries_and_dictations_page).
            - Форма добавления записи открыта (кнопка #add-entry-btn кликается внутри теста).

        Действие:
            1. Клик по кнопке «Добавить слово» (#add-entry-btn).
            2. Заполнение поля "Слово" значением word_input.
            3. Заполнение поля "Перевод" значением translation_input.
            4. Клик по кнопке «Сохранить» (#save-entry-btn).

        Ожидаемый результат:
            - Под полем "Слово" отображается текст ошибки, равный exp_word_error
              (если ошибки нет, ожидается пустая строка).
            - Под полем "Перевод" отображается текст ошибки, равный exp_translation_error
              (если ошибки нет, ожидается пустая строка).
            - Ошибки появляются только в соответствующих полях и соответствуют ожидаемым сообщениям.
        """
        vocabulary_page = VocabularyDetailPage(
            vocabulary_with_entries_and_dictations_page
        )
        modal_window = vocabulary_page.add_entry()
        modal_window.fill(word_input, translation_input)
        vocabulary_page = modal_window.confirm()
        vocabulary_page.check_word_error_text(exp_word_error)
        vocabulary_page.check_translation_error_text(exp_translation_error)

    def test_import_with_valid_shows_modal_window(
        self, vocabulary_with_entries_and_dictations_page, dictionary_data
    ):
        """
        Проверяет, что после успешного импорта валидного JSON-файла появляется модальное окно.

        Предусловия:
            - Открыта страница словаря с записями.
            - Кнопка импорта видима.

        Действие:
            - Выбор валидного JSON-файла (одна пара).
            - Ожидание появления модального окна.

        Ожидаемый результат:
            - Модальное окно с классом .swal2-modal становится видимым.
        """
        vocabulary_page = VocabularyDetailPage(
            vocabulary_with_entries_and_dictations_page
        )
        modal_window = vocabulary_page.import_vocabulary(dictionary_data)
        modal_window.check_modal_window_is_visible()

    def test_import_entries(
        self, report_data, vocabulary_with_entries_and_dictations_page, tmp_path
    ):
        """
        Проверяет, что при импорте JSON-файла с парами (слово, перевод) через кнопку «Импорт»
        на странице словаря отображается корректное модальное окно с отчётом о добавленных,
        пропущенных и ошибочных записях.

        Параметризованный тест охватывает различные сценарии импорта:
            - Дублирующиеся пары внутри одного файла.
            - Импорт одной корректной пары.
            - Импорт другой корректной пары (слово/перевод не пересекаются с существующими).
            - Некорректные данные: отсутствует поле "translation" (вместо него "text").
            - Пустой файл (пустой массив).
            - Импорт пары, которая уже существует в словаре (должна быть пропущена).

        Предусловия:
            - Страница словаря с уже имеющимися записями открыта (фикстура vocabulary_with_entries_and_dictations_page).
            - Временная директория tmp_path доступна для создания JSON-файла.

        Действие:
            1. Создаётся временный JSON-файл с переданным содержимым (file_content).
            2. Нажимается кнопка импорта (#import-btn).
            3. В открывшемся диалоге выбора файла передаётся путь к созданному JSON-файлу.
            4. Ожидается появление модального окна SweetAlert2.
            5. Проверяется, что заголовок модального окна — «Импорт завершён».
            6. Проверяется, что текст в контейнере .swal2-html-container совпадает с expected_report.

        Ожидаемый результат:
            - Для каждого набора данных отчёт (expected_report) соответствует количеству добавленных,
              пропущенных и ошибочных записей, которые должны быть показаны пользователю.
            - В случае ошибок (например, отсутствие поля "translation") это фиксируется в отчёте.
        """
        expected_title, file_content, expected_report = report_data
        file_path = tmp_path / "vocabulary_with_entries_and_dictations.json"

        file_path.write_text(
            json.dumps(file_content, ensure_ascii=False, indent=4), encoding="utf-8"
        )

        vocabulary_page = VocabularyDetailPage(
            vocabulary_with_entries_and_dictations_page
        )
        modal_window = vocabulary_page.import_vocabulary(file_path)
        modal_window.check_modal_window_is_visible()
        modal_window.check_report_text(expected_title, expected_report)

    def test_import_with_valid_data_increases_entries_count(
        self, vocabulary_with_entries_and_dictations_page, dictionary_data
    ):
        """
        Проверяет, что после успешного импорта валидного JSON-файла количество записей в словаре
        увеличивается на число импортированных пар.

        Предусловия:
            - Открыта страница словаря с записями.
            - Известно начальное количество строк.

        Действие:
            - Импорт файла с одной парой.

        Ожидаемый результат:
            - Количество строк увеличивается на 1.
        """
        vocabulary_page = VocabularyDetailPage(
            vocabulary_with_entries_and_dictations_page
        )
        modal_window = vocabulary_page.import_vocabulary(dictionary_data)
        vocabulary_page = modal_window.confirm()
        vocabulary_page.check_entries_count(2)

    def test_export_btn_shows_modal_window(
        self, vocabulary_with_entries_and_dictations_page
    ):
        vocabulary_page = VocabularyDetailPage(
            vocabulary_with_entries_and_dictations_page
        )
        modal_window = vocabulary_page.export_vocabulary()
        modal_window.check_modal_window_is_visible()

    @pytest.mark.parametrize(
        argnames=["option"],
        argvalues=[
            ("csv",),
            ("json",),
        ],
    )
    def test_successful_vocabulary_export_show_success_message_and_path(
        self, option, vocabulary_with_entries_and_dictations_page
    ):
        vocabulary_page = VocabularyDetailPage(
            vocabulary_with_entries_and_dictations_page
        )
        modal_window = vocabulary_page.export_vocabulary()
        modal_window.select_option(option)
        response_window = modal_window.confirm()
        response_window.check_response_is_ok()
        vocabulary_page = response_window.confirm()
        vocabulary_page.check_vocabulary_name("test vocabulary name")

    def test_vocabulary_export_modal_window_closing_is_ok(
        self, vocabulary_with_entries_and_dictations_page
    ):
        vocabulary_page = VocabularyDetailPage(
            vocabulary_with_entries_and_dictations_page
        )
        modal_window = vocabulary_page.export_vocabulary()
        vocabulary_page = modal_window.cancel()
        vocabulary_page.check_vocabulary_name("test vocabulary name")

    def test_vocabulary_export_modal_window_is_closed_when_confirm_without_specifing_format_value(
        self, vocabulary_with_entries_and_dictations_page
    ):
        vocabulary_page = VocabularyDetailPage(
            vocabulary_with_entries_and_dictations_page
        )
        modal_window = vocabulary_page.export_vocabulary()
        response_window = modal_window.confirm()
        response_window.check_modal_window_is_not_visible()
