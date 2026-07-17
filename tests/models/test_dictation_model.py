import pytest

from contextlib import nullcontext as does_not_raise

from tests.conftest import session
from tests.factories.factories import create_vocabulary

from sqlalchemy.exc import IntegrityError

from src.models.dictation import Dictation


@pytest.mark.parametrize(
    argnames=["n_correct", "expectation"],
    argvalues=[
        (4, does_not_raise()),
        (-1, pytest.raises(IntegrityError)),
    ],
)
def test_create_dictation(session, n_correct, expectation):
    vocabulary = create_vocabulary(session)
    dictation = Dictation(
        vocabulary_id=vocabulary.vocabulary_id,
        n_correct=n_correct,
    )
    with expectation:
        session.add(dictation)
        session.commit()
