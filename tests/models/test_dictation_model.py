import pytest

from tests.conftest import session
from tests.factories.factories import create_vocabulary

from sqlalchemy.exc import IntegrityError

from models.dictation import Dictation


def test_create_dictation(session):
    """Тест: создание нового объекта диктанта."""
    vocabulary = create_vocabulary(session)
    n_correct = 4
    dictation = Dictation(
        vocabulary_id=vocabulary.vocabulary_id,
        n_correct=n_correct,
    )
    session.add(dictation)
    session.commit()

    assert dictation.dictation_id is not None
    assert dictation.n_correct == n_correct


def test_create_dictation_with_negative_n_correct_value_raises_integrity_error(session):
    vocabulary = create_vocabulary(session)
    n_correct = -1
    dictation = Dictation(
        vocabulary_id=vocabulary.vocabulary_id,
        n_correct=n_correct,
    )
    session.add(dictation)
    with pytest.raises(IntegrityError):
        session.commit()
