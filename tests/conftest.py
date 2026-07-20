import subprocess
import time
import pytest
import requests

from typing import Any, Generator

from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from sqlalchemy import create_engine

from src.core.settings import settings
from src.core.db import get_session

from src.models.dictation import Dictation, DictationDirection
from src.models.base import Base
from src.models.vocabulary import Vocabulary
from src.models.word import Word
from src.models.translation import Translation
from src.models.entries import VocabularyEntry

from main import app

engine = create_engine(
    settings.DATABASE_URI,
    connect_args={
        "check_same_thread": False,
    },
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function", autouse=True)
def session() -> Generator[Session, Any, None]:
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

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


@pytest.fixture(scope="session")
def test_server():
    proc = subprocess.Popen(
        [
            "uvicorn",
            "main:app",
            "--host",
            "127.0.0.1",
            "--port",
            "8000",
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

    yield

    proc.terminate()
    proc.wait()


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
        Dictation(
            vocabulary_id=vocabulary.vocabulary_id,
            n_correct=1,
            direction=DictationDirection.WORD_TO_TRANSLATION,
        ),
        Dictation(
            vocabulary_id=vocabulary.vocabulary_id,
            n_correct=2,
            direction=DictationDirection.WORD_TO_TRANSLATION,
        ),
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
