import pytest

from src.repositories.word import WordRepository
from src.repositories.translation import TranslationRepository
from src.repositories.entries import VocabularyEntriesRepository
from src.repositories.vocabulary import VocabularyRepository
from src.repositories.dictation import DictationRepository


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
