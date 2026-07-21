import pytest

from contextlib import nullcontext as does_not_raise

from pydantic import ValidationError

from src.schemas.entries import VocabularyEntryCreate, VocabularyEntryUpdate


@pytest.mark.parametrize(
    argnames=["_cls", "word_id", "translation_id", "vocabulary_id", "expectation"],
    argvalues=[
        (VocabularyEntryCreate, 1, 1, 1, does_not_raise()),
        (VocabularyEntryCreate, 0, 1, 1, pytest.raises(ValidationError, match="Идентификатор слова должен быть больше или равен 1")),
        (VocabularyEntryCreate, 1, 0, 1, pytest.raises(ValidationError, match="Идентификатор перевода слова должен быть больше или равен 1")),
        (VocabularyEntryCreate, 1, 1, 0, pytest.raises(ValidationError, match="Идентификатор словаря должен быть больше или равен 1")),
        (VocabularyEntryUpdate, 1, 1, 1, does_not_raise()),
        (VocabularyEntryUpdate, 0, 1, 1, pytest.raises(ValidationError, match="Идентификатор слова должен быть больше или равен 1")),
        (VocabularyEntryUpdate, 1, 0, 1, pytest.raises(ValidationError, match="Идентификатор перевода слова должен быть больше или равен 1")),
        (VocabularyEntryUpdate, 1, 1, 0, pytest.raises(ValidationError, match="Идентификатор словаря должен быть больше или равен 1")),
    ],
)
def test_vocabulary_entry_schemas(
    _cls, word_id, translation_id, vocabulary_id, expectation
):
    with expectation:
        _cls(
            word_id=word_id,
            translation_id=translation_id,
            vocabulary_id=vocabulary_id,
        )
