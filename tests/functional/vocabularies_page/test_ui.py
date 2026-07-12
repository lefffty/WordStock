import pytest_asyncio
import pytest
import re

from playwright.async_api import async_playwright, expect

from tests.conftest import test_server


@pytest_asyncio.fixture(scope="function")
async def dictionary_page(test_server):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        await page.set_viewport_size(
            {
                "width": 1920,
                "height": 1080,
            }
        )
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
async def test_header_is_displayed(dictionary_page):
    header = dictionary_page.locator("#page-dictionaries h1")
    await expect(header).to_have_text("Мои словари", timeout=5000)


@pytest.mark.asyncio
async def test_create_new_vocabulary_button_is_displayed(dictionary_page):
    add_button = dictionary_page.locator(".add-button")
    await add_button.scroll_into_view_if_needed()
    await expect(add_button).to_be_visible(timeout=5000)


@pytest.mark.asyncio
async def test_load_new_vocabulary_button_is_displayed(dictionary_page):
    load_button = dictionary_page.locator(".load-button")
    await load_button.scroll_into_view_if_needed()
    await expect(load_button).to_be_visible(timeout=5000)


@pytest.mark.asyncio
async def test_vocabularies_cards_are_displayed(dictionary_page):
    response = await dictionary_page.request.post(
        "http://127.0.0.1:8000/vocabulary",
        data={"name": "test vocabulary"}
    )
    assert response.ok, "Failed to create vocabulary"

    menu_toggle = dictionary_page.locator(".menu-toggle")
    await menu_toggle.scroll_into_view_if_needed()
    await menu_toggle.click(force=True)

    await dictionary_page.wait_for_selector(
        '.sidebar.open',
        state='visible',
        timeout=5000
    )

    dict_menu = dictionary_page.locator("[data-page='dictionaries']")
    await dict_menu.scroll_into_view_if_needed()
    await dict_menu.click(force=True)

    await dictionary_page.wait_for_selector(
        ".vocabulary-card",
        state="visible",
        timeout=10000
    )

    first_card = dictionary_page.locator(".vocabulary-card").first
    await expect(first_card).to_be_visible()


@pytest.mark.asyncio
async def test_empty_vocabularies_list_message_is_displayed(dictionary_page):
    empty_message = dictionary_page.locator("text=У вас пока нет словарей. Создайте первый!")
    await expect(empty_message).to_be_visible(timeout=5000)
