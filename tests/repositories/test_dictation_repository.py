import pytest

from models.vocabulary import Vocabulary
from schemas.dictation import DictationCreate


@pytest.fixture
def vocabulary(session):
    """Создаёт тестовый словарь для использования в диктантах."""
    vocab = Vocabulary(name="Тестовый словарь")
    session.add(vocab)
    session.commit()
    return vocab


def test_create_dictation(dictation_repo, vocabulary):
    """Проверяет создание диктанта."""
    data = DictationCreate(vocabulary_id=vocabulary.vocabulary_id, n_correct=5)
    dictation = dictation_repo.create(data)

    assert dictation.dictation_id is not None
    assert dictation.vocabulary_id == vocabulary.vocabulary_id
    assert dictation.n_correct == 5
    assert dictation.passed_at is not None


def test_get_by_id(dictation_repo, vocabulary):
    """Проверяет получение диктанта по ID."""
    data = DictationCreate(vocabulary_id=vocabulary.vocabulary_id, n_correct=3)
    created = dictation_repo.create(data)

    found = dictation_repo.get_by_id(created.dictation_id)
    assert found is not None
    assert found.dictation_id == created.dictation_id
    assert found.n_correct == 3

    not_found = dictation_repo.get_by_id(999)
    assert not_found is None


def test_read_dictations(dictation_repo, vocabulary):
    """Проверяет получение всех диктантов (сортировка по ID)."""
    data1 = DictationCreate(vocabulary_id=vocabulary.vocabulary_id, n_correct=1)
    data2 = DictationCreate(vocabulary_id=vocabulary.vocabulary_id, n_correct=2)
    d1 = dictation_repo.create(data1)
    d2 = dictation_repo.create(data2)

    all_dictations = dictation_repo.read()
    assert len(all_dictations) == 2

    assert all_dictations[0].dictation_id == d1.dictation_id
    assert all_dictations[1].dictation_id == d2.dictation_id


def test_delete_entry_is_successful(dictation_repo, vocabulary):
    """Проверяет успешное удаление диктанта."""
    data = DictationCreate(vocabulary_id=vocabulary.vocabulary_id, n_correct=4)
    dictation = dictation_repo.create(data)
    dictation_id = dictation.dictation_id

    dictation_repo.delete(dictation_id)

    deleted = dictation_repo.get_by_id(dictation_id)
    assert deleted is None


def test_delete_entry_raises_value_error(dictation_repo):
    """Проверяет, что удаление несуществующего диктанта выбрасывает ValueError."""
    dictation_id = 999
    expected_error_msg = "Диктанта с id=999 не существует"
    with pytest.raises(ValueError, match=expected_error_msg):
        dictation_repo.delete(dictation_id)
