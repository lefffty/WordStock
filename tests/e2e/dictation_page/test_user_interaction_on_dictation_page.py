from playwright.sync_api import expect


def test_back_button_redirects_to_vocabulary_detail_page(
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
    back_btn = vocabulary_with_entries_dictation_page.locator("#back-btn")
    expect(back_btn).to_be_visible()
    back_btn.click(force=True)

    vocab_name = vocabulary_with_entries_dictation_page.locator("#vocab-name")
    expect(vocab_name).not_to_be_empty()
    expect(vocab_name).to_have_text("test vocabulary name")


def test_clicking_back_button_does_not_increase_dictation_results_count(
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
    back_btn = vocabulary_with_entries_dictation_page.locator("#back-btn")
    expect(back_btn).to_be_visible()
    back_btn.click(force=True)

    dictation_results = vocabulary_with_entries_dictation_page.locator(
        ".vocab-dictation-row"
    )
    expect(dictation_results).to_have_count(0)


def test_finish_dictation_shows_results(vocabulary_with_entries_dictation_page):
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
    row = vocabulary_with_entries_dictation_page.locator(".dictation-row").first
    input_field = row.locator("td .dictation-input")
    input_field.fill("слово")

    submit_btn = vocabulary_with_entries_dictation_page.locator("#btn-submit")
    submit_btn.click(force=True)

    modal_window = vocabulary_with_entries_dictation_page.locator(".swal2-modal")
    expect(modal_window).to_be_visible()
    expect(modal_window).not_to_be_empty()


def test_dictation_modal_contains_correct_summary(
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
    row = vocabulary_with_entries_dictation_page.locator(".dictation-row").first
    input_field = row.locator("td .dictation-input")
    input_field.fill("Слово")

    submit_btn = vocabulary_with_entries_dictation_page.locator("#btn-submit")
    submit_btn.click(force=True)

    vocabulary_with_entries_dictation_page.wait_for_selector(
        ".swal2-modal",
        timeout=15000,
        state="visible",
    )
    modal_window = vocabulary_with_entries_dictation_page.locator(".swal2-modal")
    expected_report_text = "Правильных ответов: 1 из 1"
    expect(modal_window).to_contain_text(expected_report_text)


def test_dictation_count_increases_after_successful_submission(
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
    row = vocabulary_with_entries_dictation_page.locator(".dictation-row").first
    input_field = row.locator("td .dictation-input")
    input_field.fill("слово")

    submit_btn = vocabulary_with_entries_dictation_page.locator("#btn-submit")
    submit_btn.click(force=True)

    vocabulary_with_entries_dictation_page.wait_for_selector(
        ".swal2-modal", state="visible", timeout=15000
    )
    modal_window = vocabulary_with_entries_dictation_page.locator(".swal2-modal")
    ok_btn = modal_window.locator(".swal2-confirm")
    ok_btn.click(force=True)

    dictation_result_rows = vocabulary_with_entries_dictation_page.locator(
        ".vocab-dictation-row"
    )
    expect(dictation_result_rows).to_have_count(2)


def test_dictation_all_correct_results_are_saved(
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
    row = vocabulary_with_entries_dictation_page.locator(".dictation-row").first
    input_field = row.locator("td .dictation-input")
    input_field.fill("слово")

    submit_btn = vocabulary_with_entries_dictation_page.locator("#btn-submit")
    submit_btn.click(force=True)

    vocabulary_with_entries_dictation_page.wait_for_selector(
        ".swal2-modal", state="visible", timeout=15000
    )
    modal_window = vocabulary_with_entries_dictation_page.locator(".swal2-modal")
    ok_btn = modal_window.locator(".swal2-confirm")
    ok_btn.click(force=True)

    vocabulary_with_entries_dictation_page.wait_for_selector(
        ".vocab-dictation-row",
        timeout=15000,
        state="visible",
    )
    dictation_results = vocabulary_with_entries_dictation_page.locator(
        ".vocab-dictation-row"
    )

    target_row = dictation_results.nth(1)
    cols = target_row.locator("td")
    expect(cols.nth(0)).to_have_text("2")
    expect(cols.nth(1)).to_have_text("1")
    expect(cols.nth(2)).not_to_be_empty()
    expect(cols.nth(3)).to_have_text("100%")


def test_dictation_all_incorrect_results_are_saved(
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
    row = vocabulary_with_entries_dictation_page.locator(".dictation-row").first
    input_field = row.locator("td .dictation-input")
    input_field.fill("сло")

    submit_btn = vocabulary_with_entries_dictation_page.locator("#btn-submit")
    submit_btn.click(force=True)

    vocabulary_with_entries_dictation_page.wait_for_selector(
        ".swal2-modal", state="visible", timeout=15000
    )
    modal_window = vocabulary_with_entries_dictation_page.locator(".swal2-modal")
    ok_btn = modal_window.locator(".swal2-confirm")
    ok_btn.click(force=True)

    vocabulary_with_entries_dictation_page.wait_for_selector(
        ".vocab-dictation-row",
        timeout=15000,
        state="visible",
    )
    dictation_results = vocabulary_with_entries_dictation_page.locator(
        ".vocab-dictation-row"
    )
    expect(dictation_results).to_have_count(2)

    target_row = dictation_results.nth(1)
    cols = target_row.locator("td")
    expect(cols.nth(0)).to_have_text("2")
    expect(cols.nth(1)).to_have_text("0")
    expect(cols.nth(2)).not_to_be_empty()
    expect(cols.nth(3)).to_have_text("0%")


def test_dictation_all_empty_fields_are_saved_as_incorrect(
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
    submit_btn = vocabulary_with_entries_dictation_page.locator("#btn-submit")
    submit_btn.click(force=True)

    vocabulary_with_entries_dictation_page.wait_for_selector(
        ".swal2-modal", state="visible", timeout=15000
    )
    modal_window = vocabulary_with_entries_dictation_page.locator(".swal2-modal")
    expected_report_text = "Правильных ответов: 0 из 1"
    expect(modal_window).to_be_visible()
    expect(modal_window).to_contain_text(expected_report_text)


def test_dictation_input_fields_are_cleared_after_return(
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
    row = vocabulary_with_entries_dictation_page.locator(".dictation-row").first
    input_field = row.locator("td .dictation-input")
    input_field.fill("Слово")

    submit_btn = vocabulary_with_entries_dictation_page.locator("#btn-submit")
    submit_btn.click(force=True)

    vocabulary_with_entries_dictation_page.wait_for_selector(
        ".swal2-modal", state="visible", timeout=15000
    )
    modal_window = vocabulary_with_entries_dictation_page.locator(".swal2-modal")
    ok_btn = modal_window.locator(".swal2-confirm")
    ok_btn.click(force=True)

    vocabulary_with_entries_dictation_page.wait_for_selector(
        "#vocab-name", timeout=15000, state="visible"
    )
    vocabulary_with_entries_dictation_page.wait_for_selector(
        "#dictation-btn", timeout=15000, state="visible"
    )
    dictation_btn = vocabulary_with_entries_dictation_page.locator("#dictation-btn")
    vocabulary_with_entries_dictation_page.wait_for_timeout(timeout=1000)
    dictation_btn.click(force=True)

    modal_window = vocabulary_with_entries_dictation_page.locator(".swal2-modal")

    input_field = modal_window.locator("select")
    input_field.select_option("word_to_translation")

    confirm_btn = modal_window.locator(".swal2-confirm")
    confirm_btn.click(force=True)

    modal_window.wait_for(
        state="hidden",
        timeout=5000,
    )

    vocabulary_with_entries_dictation_page.wait_for_selector(
        "h3:has-text('Диктант')", timeout=15000, state="visible"
    )

    vocabulary_with_entries_dictation_page.wait_for_selector(
        ".dictation-row", timeout=15000, state="visible"
    )
    row = vocabulary_with_entries_dictation_page.locator(".dictation-row").first
    input_field = row.locator("td .dictation-input")
    expect(input_field).to_be_empty()
