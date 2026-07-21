import pytest

from pydantic import ValidationError

from contextlib import nullcontext as does_not_raise

from src.models.dictation import DictationDirection
from src.schemas.dictation import DictationCreate


@pytest.mark.parametrize(
    argnames=["vocabulary_id", "n_correct", "direction", "expectation"],
    argvalues=[
        (1, 1, DictationDirection.WORD_TO_TRANSLATION.value, does_not_raise()),
        (
            1,
            -1,
            DictationDirection.WORD_TO_TRANSLATION.value,
            pytest.raises(ValidationError),
        ),
    ],
)
def test_create_dictation_schema(vocabulary_id, n_correct, direction, expectation):
    with expectation:
        DictationCreate(
            vocabulary_id=vocabulary_id, n_correct=n_correct, direction=direction
        )
