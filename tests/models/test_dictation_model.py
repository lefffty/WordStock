import pytest

from contextlib import nullcontext as does_not_raise

from tests.conftest import session
from tests.factories.factories import create_vocabulary

from sqlalchemy.exc import IntegrityError

from src.models.dictation import Dictation, DictationDirection


@pytest.mark.parametrize(
    argnames=["n_correct", "direction", "expectation"],
    argvalues=[
        (4, DictationDirection.WORD_TO_TRANSLATION, does_not_raise()),
        (-1, DictationDirection.WORD_TO_TRANSLATION, pytest.raises(IntegrityError)),
    ],
)
def test_create_dictation(session, n_correct, direction, expectation):
    vocabulary = create_vocabulary(session)
    dictation = Dictation(
        vocabulary_id=vocabulary.vocabulary_id,
        n_correct=n_correct,
        direction=direction,
    )
    with expectation:
        session.add(dictation)
        session.commit()
