import os
import re
import subprocess
import time
import pytest
import requests

from typing import Any, Generator

from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from sqlalchemy import create_engine, text

from playwright.sync_api import sync_playwright, expect

from fastapi.testclient import TestClient

from core.settings import settings
from core.db import get_session
from models import Dictation

from models.base import Base
from models.vocabulary import Vocabulary
from models.word import Word
from models.translation import Translation
from models.entries import VocabularyEntry

from main import app

from repositories.vocabulary import VocabularyRepository
from repositories.word import WordRepository
from repositories.translation import TranslationRepository
from repositories.dictation import DictationRepository
from repositories.entries import VocabularyEntriesRepository

engine = create_engine(
    settings.TEST_DATABASE_URI,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


client = TestClient(app=app)


@pytest.fixture(scope="function", autouse=True)
def session() -> Generator[Session, Any, None]:
    sess = TestingSessionLocal()

    def override_get_session():
        return sess

    app.dependency_overrides[get_session] = override_get_session

    try:
        yield sess
    finally:
        sess.rollback()
        sess.close()
        app.dependency_overrides.pop(get_session, None)

        Base.metadata.drop_all(engine)
        Base.metadata.create_all(engine)


@pytest.fixture(scope="session")
def test_server():
    os.environ["DATABASE_URI"] = settings.TEST_DATABASE_URI

    proc = subprocess.Popen(
        [
            "uvicorn",
            "main:app",
            "--host",
            "127.0.0.1",
            "--port",
            "8000",
            "--log-level",
            "error",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    for _ in range(30):
        try:
            response = requests.get("http://127.0.0.1:8000/")
            if response.status_code == 200:
                break
        except requests.ConnectionError:
            pass
        time.sleep(0.5)
    else:
        proc.terminate()
        proc.wait()
        raise RuntimeError("Тестовый сервер не запустился")

    yield  # передаём управление тестам

    # Останавливаем сервер после всех тестов
    proc.terminate()
    proc.wait()


@pytest.fixture(scope="session", autouse=True)
def create_tables():
    Base.metadata.create_all(engine)
    yield
    Base.metadata.drop_all(engine)


@pytest.fixture(scope="function")
def vocabulary_repo(session):
    return VocabularyRepository(session)


@pytest.fixture(scope="function")
def word_repo(session):
    return WordRepository(session)


@pytest.fixture(scope="function")
def translation_repo(session):
    return TranslationRepository(session)


@pytest.fixture(scope="function")
def entries_repo(session):
    return VocabularyEntriesRepository(session)


@pytest.fixture(scope="function")
def dictation_repo(session):
    return DictationRepository(session)


@pytest.fixture
def test_vocabulary_without_entries(session):
    vocabulary_params = {
        "name": "vocabulary",
    }
    vocabulary = Vocabulary(**vocabulary_params)

    session = TestingSessionLocal()
    session.add(vocabulary)
    session.flush()

    yield vocabulary


@pytest.fixture
def test_vocabulary_with_entries(session):
    vocabulary = Vocabulary(name="vocab")
    words = [
        Word(text="blabla"),
        Word(text="bla"),
    ]
    translations = [
        Translation(text="блабла"),
        Translation(text="бла"),
    ]

    session.add(vocabulary)
    session.add_all(words)
    session.add_all(translations)
    session.flush()

    entries = [
        VocabularyEntry(
            word_id=words[0].word_id,
            translation_id=translations[0].translation_id,
            vocabulary_id=vocabulary.vocabulary_id,
        ),
        VocabularyEntry(
            word_id=words[1].word_id,
            translation_id=translations[1].translation_id,
            vocabulary_id=vocabulary.vocabulary_id,
        ),
    ]

    session.add_all(entries)
    session.flush()

    dictations = [
        Dictation(vocabulary_id=vocabulary.vocabulary_id, n_correct=1),
        Dictation(vocabulary_id=vocabulary.vocabulary_id, n_correct=2),
    ]

    session.add_all(dictations)
    session.flush()

    yield vocabulary


@pytest.fixture
def test_words(session):
    words = [
        Word(text="blabla"),
        Word(text="bla"),
    ]

    session.add_all(words)
    session.flush()

    yield words


@pytest.fixture
def test_translations(session):
    translations = [
        Translation(text="бла"),
        Translation(text="блабла"),
    ]

    session.add_all(translations)
    session.flush()

    yield translations


@pytest.fixture
def dictionaries_page(test_server):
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
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=False,
            args=[
                "--window-position=0,0",
                "--start-maximized",
            ],
        )
        page = browser.new_page()

        response = page.request.post(
            "http://127.0.0.1:8000/vocabulary",
            data={
                "name": "test vocabulary",
            },
        )
        assert response.ok, f"Не удалось создать словарь без записей: {response.text()}"

        response = page.request.post(
            "http://127.0.0.1:8000/vocabulary",
            data={
                "name": "test vocabulary name",
            },
        )
        assert response.ok, "Не удалось создать словарь с записями"
        vocabulary_id = response.json().get("vocabulary_id")

        response = page.request.post(
            "http://127.0.0.1:8000/words", data={"text": "word"}
        )
        assert response.ok, "Не удалось создать слово"
        word_id = response.json().get("word_id")

        response = page.request.post(
            "http://127.0.0.1:8000/translations", data={"text": "слово"}
        )
        assert response.ok, "Не удалось создать перевод"
        translation_id = response.json().get("translation_id")

        response = page.request.post(
            "http://127.0.0.1:8000/entries",
            data={
                "vocabulary_id": vocabulary_id,
                "word_id": word_id,
                "translation_id": translation_id,
            },
        )
        assert response.ok, "Не удалось создать запись в словаре"

        response = page.request.post(
            "http://127.0.0.1:8000/dictation",
            data={
                "vocabulary_id": vocabulary_id,
                "n_correct": 1,
            },
        )
        assert (
            response.ok
        ), "Не удалось записать результаты диктанта по заданному словарю"

        page.goto("http://127.0.0.1:8000/")

        menu_toggle = page.locator(".menu-toggle")
        sidebar = page.locator(".sidebar")
        dict_menu = page.locator("[data-page='dictionaries']")

        menu_toggle.click(force=True)

        expect(sidebar).to_have_class(re.compile(r"\bopen\b"), timeout=5000)

        dict_menu.scroll_into_view_if_needed()
        dict_menu.click(force=True)

        yield page

        browser.close()


@pytest.fixture
def empty_dictionaries_page(test_server):
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=False,
            args=[
                "--window-position=0,0",
                "--start-maximized",
            ],
        )
        page = browser.new_page()
        page.goto("http://127.0.0.1:8000/")

        menu_toggle = page.locator(".menu-toggle")
        sidebar = page.locator(".sidebar")
        dict_menu = page.locator("[data-page='dictionaries']")

        menu_toggle.click(force=True)

        expect(sidebar).to_have_class(re.compile(r"\bopen\b"), timeout=5000)

        dict_menu.scroll_into_view_if_needed()
        dict_menu.click(force=True)

        yield page

        browser.close()


@pytest.fixture
def vocabulary_without_entries_page(dictionaries_page):
    card = dictionaries_page.locator(".vocabulary-card").nth(0)
    card.scroll_into_view_if_needed()
    card.click(force=True)

    yield dictionaries_page


@pytest.fixture
def vocabulary_with_entries_page(dictionaries_page):
    card = dictionaries_page.locator(".vocabulary-card").nth(1)
    card.scroll_into_view_if_needed()
    card.click(force=True)

    yield dictionaries_page


@pytest.fixture
def vocabulary_with_entries_dictation_page(vocabulary_with_entries_page):
    dictation_btn = vocabulary_with_entries_page.locator("#dictation-btn")
    dictation_btn.click(force=True)

    yield vocabulary_with_entries_page
