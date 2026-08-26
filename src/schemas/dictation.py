from pydantic import BaseModel, Field, field_validator

from datetime import datetime

from src.models.dictation import DictationDirection
from src.core.constants import (
    DictationConsts,
    VocabConsts
)
from src.core.errors import (
    DictationErrors,
    VocabularyErrors
)


class DictationCreate(BaseModel):
    vocabulary_id: int
    n_correct: int
    direction: DictationDirection

    @field_validator("vocabulary_id")
    @classmethod
    def validate_vocabulary_id(cls, v: int):
        if v < VocabConsts.ID_MIN_VALUE:
            raise ValueError(VocabularyErrors.ID_MIN_VALUE_ERROR_MSG)
        return v

    @field_validator("n_correct")
    @classmethod
    def validate_n_correct(cls, v: int):
        if v < DictationConsts.N_CORRECT_DEFAULT:
            raise ValueError(DictationErrors.N_CORRECT_NEGATIVE_MSG)
        return v


class DictationDetail(BaseModel):
    dictation_id: int = Field(ge=1)
    vocabulary_id: int = Field(ge=1)
    n_correct: int = Field(ge=0)
    passed_at: datetime

    @field_validator("dictation_id")
    @classmethod
    def validate_dictation_id(cls, v: int):
        if v < DictationConsts.ID_MIN_VALUE:
            raise ValueError(DictationErrors.INVALID_ID_VALUE_ERROR_MSG)
        return v

    @field_validator("vocabulary_id")
    @classmethod
    def validate_vocabulary_id(cls, v: int):
        if v < VocabConsts.ID_MIN_VALUE:
            raise ValueError(VocabularyErrors.ID_MIN_VALUE_ERROR_MSG)
        return v

    @field_validator("n_correct")
    @classmethod
    def validate_n_correct(cls, v: int):
        if v < DictationConsts.N_CORRECT_DEFAULT:
            raise ValueError(DictationErrors.N_CORRECT_NEGATIVE_MSG)
        return v
