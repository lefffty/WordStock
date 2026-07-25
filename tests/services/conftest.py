import pytest

from src.repositories.vocabulary import VocabularyRepository
from src.services.vocabulary import VocabularyService


@pytest.fixture(scope="function")
def vocabulary_repo(session):
    return VocabularyRepository(session)


@pytest.fixture(scope="function")
def vocabulary_service(vocabulary_repo):
    return VocabularyService(vocabulary_repo)
