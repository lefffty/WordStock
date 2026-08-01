from tests.ui.components.pages.home import HomePage


class TestHomePage:
    def test_home_page_elements_visible(self, home_page_fixture):
        """
        Тест проверяет отображение основных элементов на главной странице.

        Предусловия:
            - Приложение запущено и доступно по адресу http://127.0.0.1:8000/.

        Действие:
            - Открывается главная страница.
            - Проверяется наличие заголовка "Добро пожаловать в WordStock!".
            - Проверяется наличие параграфа "Это главная страница приложения.".
            - Проверяется, что боковая панель (`.sidebar`) не содержит класс `open`.
            - Проверяется, что затемнение (`.overlay`) не содержит класс `active`.

        Ожидаемый результат:
            - Все элементы отображаются корректно, боковая панель и затемнение скрыты.
        """
        home_page = HomePage(home_page_fixture)
        home_page.check_header_text("Добро пожаловать в WordStock!")
        home_page.check_paragraph_text("Это главная страница приложения.")
        home_page.check_overlay_is_not_active()
        home_page.check_sidebar_is_not_opened()

    def test_sidebar_toggle_by_overlay(self, home_page_fixture):
        """
        Тест проверяет открытие и закрытие боковой панели по клику на затемнение.

        Предусловия:
            - Главная страница загружена.
            - Боковая панель скрыта.

        Действие:
            - Клик по кнопке-гамбургеру (`.menu-toggle`) открывает панель.
            - Проверяется, что панель получает класс `open`, а оверлей — `active`.
            - Клик по координатам вне панели (имитация клика на оверлей).
            - Проверяется, что панель теряет класс `open`, а оверлей — `active`.

        Ожидаемый результат:
            - Боковая панель открывается и закрывается корректно при клике на затемнение.
        """
        home_page = HomePage(home_page_fixture)
        home_page.open_sidebar()
        home_page.check_sidebar_is_opened()
        home_page.check_overlay_is_active()
        home_page.close_sidebar_by_clicking_on_overlay(500, 200)
        home_page.check_sidebar_is_not_opened()
        home_page.check_overlay_is_not_active()

    def test_sidebar_toggle_by_close_button(self, home_page_fixture):
        """
        Тест проверяет открытие и закрытие боковой панели по кнопке закрытия (крестик).

        Предусловия:
            - Главная страница загружена в окне с разрешением 1920x1080.
            - Боковая панель скрыта.

        Действие:
            - Клик по кнопке-гамбургеру открывает панель.
            - Проверяется, что панель и оверлей получили соответствующие классы.
            - Кнопка закрытия (`.close-btn`) прокручивается в область видимости и кликается.
            - Проверяется, что панель и оверлей потеряли классы `open` и `active`.

        Ожидаемый результат:
            - Боковая панель открывается и закрывается корректно при клике на крестик.
        """
        home_page = HomePage(home_page_fixture)
        home_page.open_sidebar()
        home_page.check_sidebar_is_opened()
        home_page.check_overlay_is_active()
        home_page.close_sidebar_by_button()
        home_page.check_sidebar_is_not_opened()
        home_page.check_overlay_is_not_active()

    def test_sidebar_toggle_by_escape(self, home_page_fixture):
        """
        Тест проверяет закрытие боковой панели по клавише Escape.

        Предусловия:
            - Главная страница загружена.
            - Боковая панель скрыта.

        Действие:
            - Клик по кнопке-гамбургеру открывает панель.
            - Проверяется, что панель и оверлей получили классы `open` и `active`.
            - Нажатие клавиши Escape.
            - Проверяется, что панель и оверлей потеряли классы `open` и `active`.

        Ожидаемый результат:
            - Боковая панель закрывается по нажатию Escape.
        """
        home_page = HomePage(home_page_fixture)
        home_page.open_sidebar()
        home_page.check_overlay_is_active()
        home_page.check_sidebar_is_opened()
        home_page.close_sidebar_by_escape()
        home_page.check_overlay_is_not_active()
        home_page.check_sidebar_is_not_opened()

    def test_navigation_to_dictionaries(self, home_page_fixture):
        """
        Тест проверяет навигацию на страницу списка словарей и возврат на главную.

        Предусловия:
            - Главная страница загружена в окне с разрешением 1920x1080.
            - Боковая панель скрыта.

        Действие:
            - Открывается боковая панель по клику на гамбургер.
            - Ожидается появление класса `open` у панели.
            - Клик по пункту меню "Список словарей" (data-page="dictionaries").
            - Проверяется, что главная страница скрыта, а контейнер словарей виден.
            - Ожидается появление карточек словарей или сетки словарей.
            - Открывается панель снова и кликается пункт "Главная".
            - Проверяется, что главная страница видна, а контейнер словарей скрыт.

        Ожидаемый результат:
            - Переход на страницу списка словарей и возврат на главную работают корректно.
        """
        home_page = HomePage(home_page_fixture)
        home_page.open_sidebar()
        home_page.check_sidebar_is_opened()
        list_page = home_page.go_to_dictionaries()
        list_page.check_header_text("Мои словари")
        home_page = list_page.go_to_home_page()
        home_page.check_header_text("Добро пожаловать в WordStock!")
