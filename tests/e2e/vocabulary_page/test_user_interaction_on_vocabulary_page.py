import json
import os
import tempfile
import time

from playwright.sync_api import expect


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
    new_word_field.wait_for(timeout=15000, state="visible")
    expect(new_word_field).to_be_visible()
    new_word_field.fill("Some word")

    new_translation_field = form.locator("#new-translation-input")
    new_translation_field.wait_for(timeout=15000, state="visible")
    expect(new_translation_field).to_be_visible()
    new_translation_field.fill("Какое-то слово")

    submit_creation = form.locator("#save-entry-btn")
    expect(submit_creation).to_be_visible()
    submit_creation.click(force=True)

    entries_after = vocabulary_with_entries_and_dictations_page.locator(
        ".vocab-entry-row"
    ).count()

    assert entries_after == entries_before + 1


def test_submitting_form_with_empty_word_data_displays_word_error(
    vocabulary_with_entries_and_dictations_page,
):
    """
    Проверяет, что отправка формы с пустым полем "Слово" отображает ошибку под этим полем.

    Предусловия:
        - Открыта страница словаря с записями.
        - Открыта форма добавления записи.

    Действие:
        - Заполнение поля "Перевод".
        - Клик по #save-entry-btn.

    Ожидаемый результат:
        - Появляется элемент #word-error с текстом ошибки.
    """
    add_btn = vocabulary_with_entries_and_dictations_page.locator("#add-entry-btn")
    add_btn.wait_for(state="visible", timeout=15000)
    add_btn.click(force=True)

    new_word_input = vocabulary_with_entries_and_dictations_page.locator(
        "#new-word-input"
    )
    new_word_input.wait_for(timeout=15000, state="visible")

    new_translation_input = vocabulary_with_entries_and_dictations_page.locator(
        "#new-translation-input"
    )
    new_translation_input.wait_for(timeout=15000, state="visible")
    new_translation_input.fill("Some translation")

    submit_btn = vocabulary_with_entries_and_dictations_page.locator("#save-entry-btn")
    submit_btn.click(force=True)

    vocabulary_with_entries_and_dictations_page.wait_for_selector(
        "#word-error",
        timeout=15000,
        state="visible",
    )
    word_error = vocabulary_with_entries_and_dictations_page.locator("#word-error")
    expect(word_error).not_to_be_empty()


def test_submitting_form_with_empty_translation_data_displays_translation_error(
    vocabulary_with_entries_and_dictations_page,
):
    """
    Проверяет, что отправка формы с пустым полем "Перевод" отображает ошибку под этим полем.

    Предусловия:
        - Открыта страница словаря с записями.
        - Открыта форма добавления записи.

    Действие:
        - Заполнение поля "Слово".
        - Клик по #save-entry-btn.

    Ожидаемый результат:
        - Появляется элемент #translation-error с текстом ошибки.
    """
    add_btn = vocabulary_with_entries_and_dictations_page.locator("#add-entry-btn")
    add_btn.wait_for(state="visible", timeout=15000)
    add_btn.click(force=True)

    new_word_input = vocabulary_with_entries_and_dictations_page.locator(
        "#new-word-input"
    )
    new_word_input.wait_for(timeout=15000, state="visible")
    new_word_input.fill("Some word")

    new_translation_input = vocabulary_with_entries_and_dictations_page.locator(
        "#new-translation-input"
    )
    new_translation_input.wait_for(timeout=15000, state="visible")

    submit_btn = vocabulary_with_entries_and_dictations_page.locator("#save-entry-btn")
    submit_btn.click(force=True)

    vocabulary_with_entries_and_dictations_page.wait_for_selector(
        "#translation-error",
        timeout=15000,
        state="visible",
    )
    translation_error = vocabulary_with_entries_and_dictations_page.locator(
        "#translation-error"
    )
    expect(translation_error).not_to_be_empty()


def test_submitting_new_entry_form_with_too_long_word_data_displays_word_error(
    vocabulary_with_entries_and_dictations_page,
):
    """
    Проверяет, что отправка формы со словом, превышающим максимальную длину,
    отображает ошибку под полем "Слово".

    Предусловия:
        - Открыта страница словаря с записями.
        - Открыта форма добавления записи.

    Действие:
        - Ввод слова длиной 101 символ.
        - Заполнение поля "Перевод".
        - Клик по #save-entry-btn.

    Ожидаемый результат:
        - Появляется элемент #word-error с текстом ошибки.
    """
    add_btn = vocabulary_with_entries_and_dictations_page.locator("#add-entry-btn")
    add_btn.wait_for(state="visible", timeout=15000)
    add_btn.click(force=True)

    new_word_input = vocabulary_with_entries_and_dictations_page.locator(
        "#new-word-input"
    )
    new_word_input.wait_for(timeout=15000, state="visible")
    new_word_input.fill("a" * 101)

    new_translation_input = vocabulary_with_entries_and_dictations_page.locator(
        "#new-translation-input"
    )
    new_translation_input.wait_for(timeout=15000, state="visible")
    new_translation_input.fill("Some translation")

    submit_btn = vocabulary_with_entries_and_dictations_page.locator("#save-entry-btn")
    submit_btn.click(force=True)

    vocabulary_with_entries_and_dictations_page.wait_for_selector(
        "#word-error",
        timeout=15000,
        state="visible",
    )
    word_error = vocabulary_with_entries_and_dictations_page.locator("#word-error")
    expect(word_error).not_to_be_empty()


def test_submitting_new_entry_form_with_too_long_translation_data_displays_translation_error(
    vocabulary_with_entries_and_dictations_page,
):
    """
    Проверяет, что отправка формы с переводом, превышающим максимальную длину,
    отображает ошибку под полем "Перевод".

    Предусловия:
        - Открыта страница словаря с записями.
        - Открыта форма добавления записи.

    Действие:
        - Заполнение поля "Слово".
        - Ввод перевода длиной 101 символ.
        - Клик по #save-entry-btn.

    Ожидаемый результат:
        - Появляется элемент #translation-error с текстом ошибки.
    """
    add_btn = vocabulary_with_entries_and_dictations_page.locator("#add-entry-btn")
    add_btn.wait_for(state="visible", timeout=15000)
    add_btn.click(force=True)

    new_word_input = vocabulary_with_entries_and_dictations_page.locator(
        "#new-word-input"
    )
    new_word_input.wait_for(timeout=15000, state="visible")
    new_word_input.fill("a" * 10)

    new_translation_input = vocabulary_with_entries_and_dictations_page.locator(
        "#new-translation-input"
    )
    new_translation_input.wait_for(timeout=15000, state="visible")
    new_translation_input.fill("a" * 101)

    submit_btn = vocabulary_with_entries_and_dictations_page.locator("#save-entry-btn")
    submit_btn.click(force=True)

    vocabulary_with_entries_and_dictations_page.wait_for_selector(
        "#translation-error",
        timeout=15000,
        state="visible",
    )
    translation_error = vocabulary_with_entries_and_dictations_page.locator(
        "#translation-error"
    )
    expect(translation_error).not_to_be_empty()


def test_submitting_with_empty_fields_data_displays_word_and_translation_errors(
    vocabulary_with_entries_and_dictations_page,
):
    """
    Проверяет, что отправка формы с пустыми полями "Слово" и "Перевод" одновременно
    отображает ошибки под обоими полями.

    Предусловия:
        - Открыта страница словаря с записями.
        - Открыта форма добавления записи.

    Действие:
        - Клик по #save-entry-btn без заполнения полей.

    Ожидаемый результат:
        - Появляются элементы #word-error и #translation-error, оба не пустые.
    """
    add_btn = vocabulary_with_entries_and_dictations_page.locator("#add-entry-btn")
    add_btn.wait_for(state="visible", timeout=15000)
    add_btn.click(force=True)

    new_word_input = vocabulary_with_entries_and_dictations_page.locator(
        "#new-word-input"
    )
    new_word_input.wait_for(timeout=15000, state="visible")

    new_translation_input = vocabulary_with_entries_and_dictations_page.locator(
        "#new-translation-input"
    )
    new_translation_input.wait_for(timeout=15000, state="visible")

    submit_btn = vocabulary_with_entries_and_dictations_page.locator("#save-entry-btn")
    submit_btn.click(force=True)

    vocabulary_with_entries_and_dictations_page.wait_for_selector(
        "#word-error",
        timeout=15000,
        state="visible",
    )

    word_error = vocabulary_with_entries_and_dictations_page.locator("#word-error")
    translation_error = vocabulary_with_entries_and_dictations_page.locator(
        "#translation-error"
    )

    expect(word_error).not_to_be_empty()
    expect(translation_error).not_to_be_empty()


def test_submitting_with_too_long_fields_data_displays_word_and_translation_errors(
    vocabulary_with_entries_and_dictations_page,
):
    """
    Проверяет, что отправка формы с обоими полями, превышающими максимальную длину,
    отображает ошибки под обоими полями.

    Предусловия:
        - Открыта страница словаря с записями.
        - Открыта форма добавления записи.

    Действие:
        - Ввод слова длиной 101 символ.
        - Ввод перевода длиной 101 символ.
        - Клик по #save-entry-btn.

    Ожидаемый результат:
        - Появляются элементы #word-error и #translation-error, оба не пустые.
    """
    add_btn = vocabulary_with_entries_and_dictations_page.locator("#add-entry-btn")
    add_btn.wait_for(state="visible", timeout=15000)
    add_btn.click(force=True)

    new_word_input = vocabulary_with_entries_and_dictations_page.locator(
        "#new-word-input"
    )
    new_word_input.wait_for(timeout=15000, state="visible")
    new_word_input.fill("a" * 101)

    new_translation_input = vocabulary_with_entries_and_dictations_page.locator(
        "#new-translation-input"
    )
    new_translation_input.wait_for(timeout=15000, state="visible")
    new_translation_input.fill("a" * 101)

    submit_btn = vocabulary_with_entries_and_dictations_page.locator("#save-entry-btn")
    submit_btn.click(force=True)

    vocabulary_with_entries_and_dictations_page.wait_for_selector(
        "#word-error",
        timeout=15000,
        state="visible",
    )

    word_error = vocabulary_with_entries_and_dictations_page.locator("#word-error")
    translation_error = vocabulary_with_entries_and_dictations_page.locator(
        "#translation-error"
    )

    expect(word_error).not_to_be_empty()
    expect(translation_error).not_to_be_empty()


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


def test_import_with_empty_json_array(vocabulary_with_entries_and_dictations_page):
    """
    Проверяет, что импорт пустого JSON-массива показывает модальное окно
    с отчётом: добавлено 0, пропущено 0, ошибок 0.

    Предусловия:
        - Открыта страница словаря с записями.
        - Кнопка импорта видима.

    Действие:
        - Выбор пустого JSON-файла ([]).

    Ожидаемый результат:
        - Модальное окно появляется.
        - Заголовок: "Импорт завершён".
        - Текст отчёта: "Добавлено: 0 Пропущено (дубли): 0 Ошибок: 0".
    """
    json_data = []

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

    window_title = modal_window.locator(".swal2-title")
    expect(window_title).to_have_text("Импорт завершён")

    window_text = modal_window.locator(".swal2-html-container")
    expected_report_text = "Добавлено: 0 Пропущено (дубли): 0 Ошибок: 0"
    expect(window_text).to_have_text(expected_report_text)


def test_import_with_existing_duplicates(
    vocabulary_with_entries_and_dictations_page,
):
    """
    Проверяет, что при импорте пары, которая уже существует в словаре,
    она пропускается, и в отчёте увеличивается счётчик "Пропущено".

    Предусловия:
        - В словаре уже есть пара "word" -> "слово".

    Действие:
        - Импорт файла с той же парой.

    Ожидаемый результат:
        - Модальное окно с отчётом: "Добавлено: 0 Пропущено (дубли): 1 Ошибок: 0".
    """
    json_data = [
        {
            "word": "word",
            "translation": "слово",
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

    window_title = modal_window.locator(".swal2-title")
    expect(window_title).to_have_text("Импорт завершён")

    window_text = modal_window.locator(".swal2-html-container")
    expected_report_text = "Добавлено: 0 Пропущено (дубли): 1 Ошибок: 0"
    expect(window_text).to_have_text(expected_report_text)


def test_import_with_duplicates_within_file(
    vocabulary_with_entries_and_dictations_page,
):
    """
    Проверяет, что при импорте файла с дублирующимися парами внутри него
    одна пара добавляется, вторая пропускается, и отчёт отражает это.

    Предусловия:
        - Открыта страница словаря с записями.
        - В словаре нет пары "word" -> "translation".

    Действие:
        - Импорт файла с двумя одинаковыми парами.

    Ожидаемый результат:
        - Модальное окно с отчётом: "Добавлено: 1 Пропущено (дубли): 1 Ошибок: 0".
    """
    json_data = [
        {"word": "word", "translation": "translation"},
        {"word": "word", "translation": "translation"},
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

    window_title = modal_window.locator(".swal2-title")
    expect(window_title).to_have_text("Импорт завершён")

    window_text = modal_window.locator(".swal2-html-container")
    expected_report_text = "Добавлено: 1 Пропущено (дубли): 1 Ошибок: 0"
    expect(window_text).to_have_text(expected_report_text)


def test_import_into_empty_vocabulary(vocabulary_without_entries_page):
    """
    Проверяет, что импорт в пустой словарь успешно добавляет все пары,
    и после закрытия модального окна количество записей увеличивается.

    Предусловия:
        - Открыта страница пустого словаря.
        - Количество записей равно 0.

    Действие:
        - Импорт файла с одной парой.
        - Закрытие модального окна по кнопке OK.

    Ожидаемый результат:
        - Отчёт показывает: "Добавлено: 1 Пропущено (дубли): 0 Ошибок: 0".
        - Количество строк становится 1.
    """
    json_data = [
        {
            "word": "word",
            "translation": "translation",
        }
    ]

    _, file_path = tempfile.mkstemp(suffix=".json")

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(json_data, f, ensure_ascii=False, indent=4)

    entries_before = vocabulary_without_entries_page.locator(".vocab-entry-row").count()

    import_btn = vocabulary_without_entries_page.locator("#import-btn")

    with vocabulary_without_entries_page.expect_file_chooser() as fc_info:
        import_btn.click(force=True)

    fc_chooser = fc_info.value
    fc_chooser.set_files(file_path)

    modal_window = vocabulary_without_entries_page.locator(".swal2-modal")

    window_title = modal_window.locator(".swal2-title")
    expect(window_title).to_have_text("Импорт завершён")

    window_text = modal_window.locator(".swal2-html-container")
    expected_report_text = "Добавлено: 1 Пропущено (дубли): 0 Ошибок: 0"
    expect(window_text).to_have_text(expected_report_text)

    ok_btn = vocabulary_without_entries_page.locator(".swal2-confirm")
    ok_btn.click(force=True)

    expect(vocabulary_without_entries_page.locator(".vocab-entry-row")).to_have_count(
        entries_before + 1,
        timeout=15000,
    )


def test_import_with_valid_data_shows_valid_import_information(
    vocabulary_with_entries_and_dictations_page,
):
    """
    Проверяет, что модальное окно импорта содержит корректную информацию
    о количестве добавленных, пропущенных и ошибочных записей.

    Предусловия:
        - Открыта страница словаря с записями.
        - Импорт валидного файла.

    Ожидаемый результат:
        - Заголовок "Импорт завершён".
        - Текст: "Добавлено: 1 Пропущено (дубли): 0 Ошибок: 0".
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
    modal_window.wait_for(
        timeout=15000,
        state="visible",
    )

    window_title = modal_window.locator(".swal2-title")
    expect(window_title).to_have_text("Импорт завершён")

    window_text = modal_window.locator(".swal2-html-container")
    expect(window_text).to_have_text("Добавлено: 1 Пропущено (дубли): 0 Ошибок: 0")


def test_import_with_invalid_data_show_valid_import_information(
    vocabulary_with_entries_and_dictations_page,
):
    """
    Проверяет, что при импорте данных с отсутствующим полем (например, "translation")
    ошибка фиксируется в отчёте и отображается в модальном окне.

    Предусловия:
        - Открыта страница словаря с записями.
        - Импорт файла с полем "text" вместо "translation".

    Ожидаемый результат:
        - Заголовок "Импорт завершён".
        - Текст: "Добавлено: 0 Пропущено (дубли): 0 Ошибок: 1".
    """
    json_data = [
        {
            "word": "word",
            "text": "translation",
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
    modal_window.wait_for(
        timeout=15000,
        state="visible",
    )

    window_title = modal_window.locator(".swal2-title")
    expect(window_title).to_have_text("Импорт завершён")

    window_text = modal_window.locator(".swal2-html-container")
    expect(window_text).to_have_text("Добавлено: 0 Пропущено (дубли): 0 Ошибок: 1")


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

    if os.path.exists(file_path):
        for attempt in range(3):
            try:
                os.remove(file_path)
                break
            except PermissionError:
                time.sleep(0.5)
