from pydantic import BaseModel, field_validator

from src.core.errors import (
    TranslationErrors,
    VocabularyErrors,
    WordErrors,
)


class VocabularyEntryBase(BaseModel):
    word_id: int
    translation_id: int
    vocabulary_id: int

    @field_validator("word_id")
    @classmethod
    def validate_word_id(cls, v: int) -> int:
        if v < 1:
            raise ValueError(WordErrors.ID_MIN_VALUE_ERROR_MSG)
        return v

    @field_validator("translation_id")
    @classmethod
    def validate_translation_id(cls, v: int) -> int:
        if v < 1:
            raise ValueError(TranslationErrors.ID_MIN_VALUE_ERROR_MSG)
        return v

    @field_validator("vocabulary_id")
    @classmethod
    def validate_vocabulary_id(cls, v: int) -> int:
        if v < 1:
            raise ValueError(VocabularyErrors.ID_MIN_VALUE_ERROR_MSG)
        return v


class VocabularyEntryCreate(VocabularyEntryBase):
    pass


class VocabularyEntryUpdate(VocabularyEntryBase):
    pass
