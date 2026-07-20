import pytest

from pydantic import ValidationError

from src.models.dictation import DictationDirection
from src.schemas.dictation import DictationCreate


def test_dictation_create_schema_does_not_raises_validation_error():
    DictationCreate(
        vocabulary_id=1,
        n_correct=1,
        direction=DictationDirection.TRANSLATION_TO_WORD.value,
    )


def test_dictation_create_schema_negative_n_correct_raises_validation_error():
    with pytest.raises(ValidationError):
        DictationCreate(vocabulary_id=1, n_correct=-1)
