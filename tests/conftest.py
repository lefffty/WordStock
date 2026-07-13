import os
import threading

import uvicorn
from typing import Any, Generator

from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from sqlalchemy import create_engine, text

from fastapi.testclient import TestClient

import pytest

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

    with engine.connect() as conn:
        conn.execute(text("PRAGMA foreign_keys=OFF"))
        for table in Base.metadata.sorted_tables:
            conn.execute(text(f"DELETE FROM {table.name}"))
        conn.execute(text("PRAGMA foreign_keys=ON"))
        conn.commit()


@pytest.fixture(scope="function")
def test_server():
    os.environ["DATABASE_URI"] = "sqlite:///:memory:"

    from main import app

    def run_server():
        uvicorn.run(app, host="127.0.0.1", port=8000)

    thread = threading.Thread(target=run_server, daemon=True)
    thread.start()

    for _ in range(30):
        try:
            import requests

            response = requests.get("http://127.0.0.1:8000/")
            if response.status_code == 200:
                break
        except requests.ConnectionError:
            pass
        time.sleep(0.5)
    else:
        raise RuntimeError("Тестовый сервер не запустился")

    yield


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
