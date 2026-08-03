import re

from playwright.sync_api import Page, expect


class HomePage:
    def __init__(self, page: Page):
        self._page = page

        self._header = page.locator("#page-home h1")
        self._paragraph = page.locator("#page-home p")
        self._sidebar = page.locator(".sidebar")
        self._overlay = page.locator(".overlay")
        self._menu_toggle = page.locator(".menu-toggle")
        self._close_btn = page.locator(".close-btn")
        self._dict_menu = page.locator("[data-page='dictionaries']")

    def check_header_text(self, text: str):
        expect(self._header).to_have_text(text)

    def check_paragraph_text(self, text: str):
        expect(self._paragraph).to_have_text(text)

    def check_sidebar_is_not_opened(self):
        expect(self._sidebar).not_to_have_class(re.compile(r"\bopen\b"))

    def check_sidebar_is_opened(self):
        expect(self._sidebar).to_have_class(re.compile(r"\bopen\b"))

    def check_overlay_is_not_active(self):
        expect(self._overlay).not_to_have_class(re.compile(r"\bactive\b"))

    def check_overlay_is_active(self):
        expect(self._overlay).to_have_class(re.compile(r"\bactive\b"))

    def open_sidebar(self):
        self._menu_toggle.click(force=True)

    def close_sidebar_by_clicking_on_overlay(self):
        box = self._overlay.bounding_box()
        if box:
            x = box["x"] + box["width"] / 2
            y = box["y"] + box["height"] / 2
            self._page.mouse.click(x, y)
            self._page.wait_for_timeout(timeout=1000)

    def close_sidebar_by_button(self):
        self._close_btn.scroll_into_view_if_needed()
        expect(self._close_btn).to_be_visible(timeout=15000)
        self._close_btn.click(force=True)

    def close_sidebar_by_escape(self):
        self._page.keyboard.press("Escape")

    def go_to_dictionaries(self):
        self._dict_menu.scroll_into_view_if_needed()
        self._dict_menu.click(force=True)
        from tests.ui.components.pages.vocabulary_list import VocabularyListPage

        return VocabularyListPage(self._page)
