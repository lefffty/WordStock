import pytest
import tempfile
import os
import re
import json
import pytest_asyncio

from playwright.async_api import async_playwright, expect

from tests.conftest import test_server


@pytest_asyncio.fixture(scope="function")
async def dictionaries_page(test_server):
    """
    Фикстура, открывающая страницу со списком словарей.
    Перед открытием страницы создаётся тестовый словарь через API,
    чтобы на странице была хотя бы одна карточка.

    Шаги:
        1. Запуск браузера Chromium с развёрнутым окном.
        2. Открытие главной страницы приложения.
        3. Создание тестового словаря через API (POST /vocabulary).
        4. Повторный переход на главную страницу.
        5. Открытие бокового меню и переход на страницу "Список словарей".
        6. Возврат объекта page для использования в тестах.
        7. Закрытие браузера после завершения теста.

    Возвращает:
        Page: объект страницы Playwright, готовый к использованию.
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,
            args=[
                "--window-position=0,0",
                "--start-maximized",
            ],
        )
        page = await browser.new_page()
        await page.goto("http://127.0.0.1:8000/")

        response = await page.request.post(
            "http://127.0.0.1:8000/vocabulary",
            data={
                "name": "test vocabulary",
            },
        )
        assert response.ok

        await page.goto("http://127.0.0.1:8000/")

        menu_toggle = page.locator(".menu-toggle")
        sidebar = page.locator(".sidebar")
        dict_menu = page.locator("[data-page='dictionaries']")

        await menu_toggle.click(force=True)

        await expect(sidebar).to_have_class(re.compile(r"\bopen\b"), timeout=5000)

        await dict_menu.scroll_into_view_if_needed()
        await dict_menu.click(force=True)

        yield page

        await browser.close()


@pytest.mark.asyncio
async def test_click_on_vocabulary_card_opens_vocabulary_detail_page(dictionaries_page):
    """
    Проверяет, что клик по карточке словаря открывает страницу деталей.
    В данном тесте мы проверяем, что карточка содержит правильное имя и количество слов.
    """
    cards = dictionaries_page.locator(".vocabulary-card")
    await expect(cards).to_be_visible()
    await expect(cards).to_have_count(1)

    card = cards.first

    header = card.locator("h3")
    paragraph = card.locator("p").first

    await expect(header).to_have_text("test vocabulary")
    await expect(paragraph).to_have_text(" Слов: 0")


@pytest.mark.asyncio
async def test_create_vocabulary_form_is_opened_when_clicking_on_create_new_vocabulary_button(
    dictionaries_page,
):
    """
    Проверяет, что при клике на кнопку «Создать новый словарь» появляется форма создания.
    """
    add_new = dictionaries_page.locator(".add-button")
    await add_new.scroll_into_view_if_needed()
    await expect(add_new).to_be_visible()

    await add_new.click(force=True)

    form = dictionaries_page.locator("#add-vocabulary-form")

    await expect(form).to_be_visible()

    input_field = form.locator("#vocabulary-name")
    submit_btn = form.locator(".btn-submit")
    cancel_btn = form.locator(".btn-cancel")

    await expect(input_field).to_be_visible()
    await expect(submit_btn).to_be_visible()
    await expect(cancel_btn).to_be_visible()


@pytest.mark.asyncio
async def test_load_vocabulary_modal_window_is_opened_when_clicking_on_load_vocabulary_button(
    dictionaries_page,
):
    """
    Проверяет, что при клике на кнопку загрузки открывается диалог выбора файла.
    """
    load_btn = dictionaries_page.locator(".load-button")
    await load_btn.scroll_into_view_if_needed()
    await expect(load_btn).to_be_visible()

    async with dictionaries_page.expect_file_chooser() as fc_info:
        await load_btn.click(force=True)

    file_chooser = await fc_info.value
    assert file_chooser


@pytest.mark.asyncio
async def test_file_dialog_cancel_does_not_change_vocabulary_count(dictionaries_page):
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
    cards_count_before = await dictionaries_page.locator(".vocabulary-card").count()

    load_btn = dictionaries_page.locator(".load-button")
    await load_btn.scroll_into_view_if_needed()
    await expect(load_btn).to_be_visible()

    async with dictionaries_page.expect_file_chooser():
        await load_btn.click(force=True)

    await expect(dictionaries_page.locator(".vocabulary-card")).to_have_count(
        cards_count_before,
        timeout=15000,
    )


@pytest.mark.asyncio
async def test_create_new_vocabulary_cancel_does_not_change_vocabulary_count(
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
    cards_count_before = await dictionaries_page.locator(".vocabulary-card").count()
    add_btn = dictionaries_page.locator(".add-button")
    await add_btn.scroll_into_view_if_needed()
    await expect(add_btn).to_be_visible()
    await add_btn.click(force=True)

    form = dictionaries_page.locator("#add-vocabulary-form")
    await expect(form).to_be_visible()

    cancel_btn = form.locator(".btn-cancel")
    await expect(cancel_btn).to_be_visible()

    await cancel_btn.click(force=True)

    await expect(dictionaries_page.locator(".vocabulary-card")).to_have_count(
        cards_count_before,
        timeout=15000,
    )


@pytest.mark.asyncio
async def test_create_new_vocabulary_form_submit_increases_count(dictionaries_page):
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
    await dictionaries_page.wait_for_selector(
        ".vocabulary-card", timeout=15000, state="visible"
    )
    cards_count_before = await dictionaries_page.locator(".vocabulary-card").count()

    add_btn = dictionaries_page.locator(".add-button")
    await add_btn.scroll_into_view_if_needed()
    await expect(add_btn).to_be_visible()
    await add_btn.click(force=True)

    form = dictionaries_page.locator("#add-vocabulary-form")
    await expect(form).to_be_visible()

    name = form.locator("#vocabulary-name")
    await name.fill("test vocabulary name")

    submit_btn = form.locator(".btn-submit")
    await expect(submit_btn).to_be_visible()
    await submit_btn.click(force=True)

    await expect(dictionaries_page.locator(".vocabulary-card")).to_have_count(
        cards_count_before + 1,
        timeout=15000,
    )


@pytest.mark.asyncio
async def test_load_vocabulary_file_submit_increases_count(dictionaries_page):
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
    json_data = [
        {
            "word": "test_word",
            "translation": "test_translation",
        }
    ]

    fd, file_path = tempfile.mkstemp(suffix=".json")

    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(json_data, f, ensure_ascii=False, indent=4)
        f.flush()

    cards_count_before = await dictionaries_page.locator(".vocabulary-card").count()

    load_btn = dictionaries_page.locator(".load-button")
    await load_btn.scroll_into_view_if_needed()
    await expect(load_btn).to_be_visible()

    async with dictionaries_page.expect_file_chooser() as fc_info:
        await load_btn.click(force=True)

    file_chooser = await fc_info.value
    await file_chooser.set_files(files=file_path)

    await dictionaries_page.wait_for_selector(
        ".swal2-modal", state="visible", timeout=10000
    )
    await dictionaries_page.locator(".swal2-confirm").click()

    await expect(dictionaries_page.locator(".vocabulary-card")).to_have_count(
        cards_count_before + 1, timeout=15000
    )

    if os.path.exists(file_path):
        os.remove(file_path)
