from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from sqlalchemy import create_engine

import pytest

from core.settings import settings
from models.base import Base

from repositories.vocabulary import VocabularyRepository
from repositories.word import WordRepository
from repositories.translation import TranslationRepository
from repositories.dictation import DictationRepository
from repositories.entries import VocabularyEntriesRepository


@pytest.fixture(scope="function")
def session():
    engine = create_engine(
        settings.TEST_DATABASE_URI,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(engine)

    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.rollback()
        session.close()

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
