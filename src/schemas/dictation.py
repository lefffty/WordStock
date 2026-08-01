from pydantic import BaseModel, Field, field_validator

from datetime import datetime

from src.models.dictation import DictationDirection
from src.core.constants import (
    DICTATION_N_CORRECT_DEFAULT,
    VOCAB_ID_MIN_VALUE,
    DICTATION_ID_MIN_VALUE,
)
from src.core.errors import (
    VOCAB_MIN_ID_VALUE_ERROR_MSG,
    DICTATION_INVALID_N_CORRECT_ERROR_MSG,
    DICTATION_INVALID_ID_VALUE_ERROR_MSG,
)


class DictationCreate(BaseModel):
    vocabulary_id: int
    n_correct: int
    direction: DictationDirection

    @field_validator("vocabulary_id")
    @classmethod
    def validate_vocabulary_id(cls, v: int):
        if v < VOCAB_ID_MIN_VALUE:
            raise ValueError(VOCAB_MIN_ID_VALUE_ERROR_MSG)
        return v

    @field_validator("n_correct")
    @classmethod
    def validate_n_correct(cls, v: int):
        if v < DICTATION_N_CORRECT_DEFAULT:
            raise ValueError(DICTATION_INVALID_N_CORRECT_ERROR_MSG)
        return v


class DictationDetail(BaseModel):
    dictation_id: int = Field(ge=1)
    vocabulary_id: int = Field(ge=1)
    n_correct: int = Field(ge=0)
    passed_at: datetime

    @field_validator("dictation_id")
    @classmethod
    def validate_dictation_id(cls, v: int):
        if v < DICTATION_ID_MIN_VALUE:
            raise ValueError(DICTATION_INVALID_ID_VALUE_ERROR_MSG)
        return v

    @field_validator("vocabulary_id")
    @classmethod
    def validate_vocabulary_id(cls, v: int):
        if v < VOCAB_ID_MIN_VALUE:
            raise ValueError(VOCAB_MIN_ID_VALUE_ERROR_MSG)
        return v

    @field_validator("n_correct")
    @classmethod
    def validate_n_correct(cls, v: int):
        if v < DICTATION_N_CORRECT_DEFAULT:
            raise ValueError(DICTATION_INVALID_N_CORRECT_ERROR_MSG)
        return v
