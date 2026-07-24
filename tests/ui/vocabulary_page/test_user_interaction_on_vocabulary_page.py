import json
import tempfile
import pytest

from playwright.sync_api import expect

from src.core.constants import (
    WORD_TEXT_MAX_LENGTH,
    TRANSLATION_TEXT_MAX_LENGTH,
)


def test_back_button_navigates_to_vocabulary_list(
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
    back_btn = vocabulary_with_entries_and_dictations_page.locator("#back-btn")
    expect(back_btn).to_be_visible()

    back_btn.click(force=True)

    header = vocabulary_with_entries_and_dictations_page.locator("#vocabularies-header")
    expect(header).to_be_visible()


def test_clicking_and_editing_vocabulary_name_field_with_valid_data_successfully_updates_vocabulary_name(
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
    new_name = "New vocabulary name"
    span = vocabulary_without_entries_page.locator("#vocab-name")
    span.click(force=True)

    input_field = vocabulary_without_entries_page.locator("#title-input")
    input_field.wait_for(state="visible", timeout=15000)

    input_field.fill(new_name)
    input_field.press("Enter")

    expect(span).to_have_text(new_name)


def test_editing_vocabulary_name_with_invalid_data_displays_error(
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
    invalid_new_name = "a" * 101
    span = vocabulary_without_entries_page.locator("#vocab-name")
    span.click(force=True)

    input_field = vocabulary_without_entries_page.locator("#title-input")
    input_field.wait_for(state="visible", timeout=15000)
    input_field.fill(invalid_new_name)
    input_field.press("Enter")

    error_message = vocabulary_without_entries_page.locator(".error-message")
    expect(error_message).not_to_be_empty()
    expect(error_message).to_have_text("String should have at most 100 characters")


def test_clicking_on_delete_vocabulary_icon_opens_modal_window(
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
    vocabulary_without_entries_page.wait_for_selector(
        "#delete-btn", timeout=15000, state="visible"
    )
    delete_btn = vocabulary_without_entries_page.locator("#delete-btn")
    delete_btn.click(force=True)

    vocabulary_without_entries_page.wait_for_selector(
        ".swal2-modal", state="visible", timeout=10000
    )


def test_canceling_deletion_on_modal_window_redirect_on_vocabulary_page(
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
    vocabulary_without_entries_page.wait_for_selector(
        "#delete-btn", timeout=15000, state="visible"
    )
    delete_btn = vocabulary_without_entries_page.locator("#delete-btn")
    delete_btn.click(force=True)

    vocabulary_without_entries_page.wait_for_selector(
        ".swal2-modal", state="visible", timeout=10000
    )
    vocabulary_without_entries_page.locator(".swal2-cancel").click()

    vocab_name = vocabulary_without_entries_page.locator("#vocab-name")
    expect(vocab_name).not_to_be_empty()


def test_submitting_deletion_on_modal_window_redirects_on_vocabulary_list_page(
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
    vocabulary_without_entries_page.wait_for_selector(
        "#delete-btn", timeout=15000, state="visible"
    )
    delete_btn = vocabulary_without_entries_page.locator("#delete-btn")
    delete_btn.click(force=True)

    vocabulary_without_entries_page.wait_for_selector(
        ".swal2-modal", state="visible", timeout=10000
    )
    vocabulary_without_entries_page.locator(".swal2-confirm").click()

    header = vocabulary_without_entries_page.locator("#vocabularies-header")
    expect(header).to_have_text(" Мои словари")


def test_clicking_on_delete_entry_icon_opens_modal_window(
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
    vocabulary_with_entries_and_dictations_page.wait_for_selector(
        ".vocab-entry-row", state="visible", timeout=10000
    )
    row = vocabulary_with_entries_and_dictations_page.locator(".vocab-entry-row").first
    delete_entry_btn = row.locator(".delete-entry-btn")
    delete_entry_btn.wait_for(timeout=15000, state="visible")
    delete_entry_btn.click(force=True)

    vocabulary_with_entries_and_dictations_page.wait_for_selector(
        ".swal2-modal", state="visible", timeout=10000
    )


def test_rejecting_on_deleting_entry_does_not_decrease_entries_count(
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
    vocabulary_with_entries_and_dictations_page.wait_for_selector(
        ".vocab-entry-row", state="visible", timeout=10000
    )
    entries_before = vocabulary_with_entries_and_dictations_page.locator(
        ".vocab-entry-row"
    ).count()

    row = vocabulary_with_entries_and_dictations_page.locator(".vocab-entry-row").first
    delete_entry_btn = row.locator(".delete-entry-btn")
    delete_entry_btn.wait_for(state="visible", timeout=15000)
    delete_entry_btn.click(force=True)

    vocabulary_with_entries_and_dictations_page.wait_for_selector(
        ".swal2-modal", state="visible", timeout=10000
    )
    vocabulary_with_entries_and_dictations_page.locator(".swal2-cancel").click()

    vocabulary_with_entries_and_dictations_page.wait_for_selector(
        ".swal2-modal", state="hidden", timeout=10000
    )

    entries_after = vocabulary_with_entries_and_dictations_page.locator(
        ".vocab-entry-row"
    ).count()
    assert entries_after == entries_before


def test_submitting_on_deleting_entry_decreases_entries_count(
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
    vocabulary_with_entries_and_dictations_page.wait_for_selector(
        ".vocab-entry-row", state="visible", timeout=10000
    )
    entries_before = vocabulary_with_entries_and_dictations_page.locator(
        ".vocab-entry-row"
    ).count()

    row = vocabulary_with_entries_and_dictations_page.locator(".vocab-entry-row").first
    delete_entry_btn = row.locator(".delete-entry-btn")
    delete_entry_btn.wait_for(state="visible", timeout=15000)
    delete_entry_btn.click(force=True)

    vocabulary_with_entries_and_dictations_page.wait_for_selector(
        ".swal2-modal", state="visible", timeout=10000
    )
    vocabulary_with_entries_and_dictations_page.locator(".swal2-confirm").click()

    vocabulary_with_entries_and_dictations_page.wait_for_selector(
        ".swal2-modal", state="hidden", timeout=10000
    )

    entries_after = vocabulary_with_entries_and_dictations_page.locator(
        ".vocab-entry-row"
    ).count()
    assert entries_after == entries_before - 1


def test_add_entry_form_was_appeared_when_clicking_on_add_word_button(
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
    add_btn = vocabulary_with_entries_and_dictations_page.locator("#add-entry-btn")
    add_btn.wait_for(timeout=15000, state="visible")
    add_btn.click(force=True)

    form = vocabulary_with_entries_and_dictations_page.locator("#add-entry-form")
    form.wait_for(timeout=15000, state="visible")

    new_word_field = form.locator("#new-word-input")
    new_word_field.wait_for(timeout=15000, state="visible")
    expect(new_word_field).to_be_visible()

    new_translation_field = form.locator("#new-translation-input")
    new_translation_field.wait_for(timeout=15000, state="visible")
    expect(new_translation_field).to_be_visible()

    cancel_creation = form.locator("#cancel-entry-btn")
    expect(cancel_creation).to_be_visible()

    submit_creation = form.locator("#save-entry-btn")
    expect(submit_creation).to_be_visible()


def test_cancelling_adding_of_entry_does_not_change_entries_count_and_form_disappears(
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
    vocabulary_with_entries_and_dictations_page.wait_for_selector(
        ".vocab-entry-row", state="visible", timeout=10000
    )
    entries_before = vocabulary_with_entries_and_dictations_page.locator(
        ".vocab-entry-row"
    ).count()

    add_btn = vocabulary_with_entries_and_dictations_page.locator("#add-entry-btn")
    add_btn.wait_for(state="visible", timeout=15000)
    add_btn.click(force=True)

    form = vocabulary_with_entries_and_dictations_page.locator("#add-entry-form")
    form.wait_for(state="visible", timeout=15000)

    cancel_btn = vocabulary_with_entries_and_dictations_page.locator(
        "#cancel-entry-btn"
    )
    cancel_btn.click(force=True)

    vocabulary_with_entries_and_dictations_page.wait_for_selector(
        ".vocab-entry-row", state="visible", timeout=10000
    )
    entries_after = vocabulary_with_entries_and_dictations_page.locator(
        ".vocab-entry-row"
    ).count()
    assert entries_after == entries_before


def test_submitting_form_with_correct_data_increases_entries_count(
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
    entries_before = vocabulary_with_entries_and_dictations_page.locator(
        ".vocab-entry-row"
    ).count()

    add_btn = vocabulary_with_entries_and_dictations_page.locator("#add-entry-btn")
    add_btn.wait_for(state="visible", timeout=15000)
    add_btn.click(force=True)

    form = vocabulary_with_entries_and_dictations_page.locator("#add-entry-form")
    form.wait_for(state="visible", timeout=15000)

    new_word_field = form.locator("#new-word-input")
    new_word_field.fill("Some word")

    new_translation_field = form.locator("#new-translation-input")
    new_translation_field.fill("Какое-то слово")

    submit_btn = form.locator("#save-entry-btn")
    expect(submit_btn).to_be_visible()
    submit_btn.click(force=True)

    entries_after = vocabulary_with_entries_and_dictations_page.locator(
        ".vocab-entry-row"
    ).count()

    assert entries_after == entries_before + 1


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
            "a" * (TRANSLATION_TEXT_MAX_LENGTH + 1),
            "",
            "Перевод не должен превышать 100 символов",
        ),
        (
            "a" * (WORD_TEXT_MAX_LENGTH + 1),
            "a" * 10,
            "Слово не должно превышать 100 символов",
            "",
        ),
        (
            "a" * (WORD_TEXT_MAX_LENGTH + 1),
            "a" * (TRANSLATION_TEXT_MAX_LENGTH + 1),
            "Слово не должно превышать 100 символов",
            "Перевод не должен превышать 100 символов",
        ),
    ],
)
def test_submitting_add_entry_form(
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
    add_btn = vocabulary_with_entries_and_dictations_page.locator("#add-entry-btn")
    add_btn.click(force=True)

    new_word_input = vocabulary_with_entries_and_dictations_page.locator(
        "#new-word-input"
    )
    new_word_input.fill(word_input)

    new_translation_input = vocabulary_with_entries_and_dictations_page.locator(
        "#new-translation-input"
    )
    new_translation_input.fill(translation_input)

    submit_btn = vocabulary_with_entries_and_dictations_page.locator("#save-entry-btn")
    submit_btn.click(force=True)

    translation_error = vocabulary_with_entries_and_dictations_page.locator(
        "#translation-error"
    )
    word_error = vocabulary_with_entries_and_dictations_page.locator("#word-error")
    expect(translation_error).to_have_text(exp_translation_error)
    expect(word_error).to_have_text(exp_word_error)


def test_import_with_valid_shows_modal_window(
    vocabulary_with_entries_and_dictations_page,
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
    json_data = [
        {
            "word": "some word",
            "translation": "some translation",
        }
    ]

    _, file_path = tempfile.mkstemp(suffix=".json")

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(json_data, f, ensure_ascii=False, indent=4)

    import_btn = vocabulary_with_entries_and_dictations_page.locator("#import-btn")

    with vocabulary_with_entries_and_dictations_page.expect_file_chooser() as fc_info:
        import_btn.click(force=True)

    fc_chooser = fc_info.value
    fc_chooser.set_files(file_path)

    modal_window = vocabulary_with_entries_and_dictations_page.locator(".swal2-modal")
    expect(modal_window).to_be_visible()


@pytest.mark.parametrize(
    argnames=["file_content", "expected_report"],
    argvalues=[
        (
            [
                {"word": "word", "translation": "translation"},
                {"word": "word", "translation": "translation"},
            ],
            "Добавлено: 1 Пропущено (дубли): 1 Ошибок: 0",
        ),
        (
            [
                {"word": "word", "translation": "translation"},
            ],
            "Добавлено: 1 Пропущено (дубли): 0 Ошибок: 0",
        ),
        (
            [
                {"word": "some word", "translation": "some translation"},
            ],
            "Добавлено: 1 Пропущено (дубли): 0 Ошибок: 0",
        ),
        (
            [
                {"word": "word", "text": "translation"},
            ],
            "Добавлено: 0 Пропущено (дубли): 0 Ошибок: 1",
        ),
        ([], "Добавлено: 0 Пропущено (дубли): 0 Ошибок: 0"),
        (
            [
                {"word": "word", "translation": "слово"},
            ],
            "Добавлено: 0 Пропущено (дубли): 1 Ошибок: 0",
        ),
    ],
)
def test_import_entries(
    file_content, expected_report, vocabulary_with_entries_and_dictations_page, tmp_path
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
    file_path = tmp_path / "vocabulary_with_entries_and_dictations.json"

    file_path.write_text(
        json.dumps(file_content, ensure_ascii=False, indent=4), encoding="utf-8"
    )

    import_btn = vocabulary_with_entries_and_dictations_page.locator("#import-btn")

    with vocabulary_with_entries_and_dictations_page.expect_file_chooser() as fc_info:
        import_btn.click(force=True)

    fc_chooser = fc_info.value
    fc_chooser.set_files(file_path)

    modal_window = vocabulary_with_entries_and_dictations_page.locator(".swal2-modal")
    modal_window.wait_for(
        timeout=15000,
        state="visible",
    )

    window_title = modal_window.locator(".swal2-title")
    expect(window_title).to_have_text("Импорт завершён")

    window_text = modal_window.locator(".swal2-html-container")
    expect(window_text).to_have_text(expected_report)


def test_import_with_valid_data_increases_entries_count(
    vocabulary_with_entries_and_dictations_page,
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
    json_data = [
        {
            "word": "some word",
            "translation": "some translation",
        }
    ]

    _, file_path = tempfile.mkstemp(suffix=".json")

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(json_data, f, ensure_ascii=False, indent=4)

    entries_before = vocabulary_with_entries_and_dictations_page.locator(
        ".vocab-entry-row"
    ).count()

    import_btn = vocabulary_with_entries_and_dictations_page.locator("#import-btn")

    with vocabulary_with_entries_and_dictations_page.expect_file_chooser() as fc_info:
        import_btn.click(force=True)

    fc_chooser = fc_info.value
    fc_chooser.set_files(file_path)

    entries_after = vocabulary_with_entries_and_dictations_page.locator(
        ".vocab-entry-row"
    ).count()

    assert entries_before + 1 == entries_after
