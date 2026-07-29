from pydantic import BaseModel, field_validator

from src.core.errors import (
    VOCAB_MIN_ID_VALUE_ERROR_MSG,
    WORD_ID_MIN_VALUE_ERROR_MSG,
    TRANSLATION_ID_MIN_VALUE_ERROR_MSG,
)


class VocabularyEntryBase(BaseModel):
    word_id: int
    translation_id: int
    vocabulary_id: int

    @field_validator("word_id")
    @classmethod
    def validate_word_id(cls, v: int) -> int:
        if v < 1:
            raise ValueError(WORD_ID_MIN_VALUE_ERROR_MSG)
        return v

    @field_validator("translation_id")
    @classmethod
    def validate_translation_id(cls, v: int) -> int:
        if v < 1:
            raise ValueError(TRANSLATION_ID_MIN_VALUE_ERROR_MSG)
        return v

    @field_validator("vocabulary_id")
    @classmethod
    def validate_vocabulary_id(cls, v: int) -> int:
        if v < 1:
            raise ValueError(VOCAB_MIN_ID_VALUE_ERROR_MSG)
        return v


class VocabularyEntryCreate(VocabularyEntryBase):
    pass


class VocabularyEntryUpdate(VocabularyEntryBase):
    pass
