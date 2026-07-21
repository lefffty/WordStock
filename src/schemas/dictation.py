from pydantic import BaseModel, Field, field_validator

from datetime import datetime

from src.models.dictation import DictationDirection


class DictationCreate(BaseModel):
    vocabulary_id: int
    n_correct: int
    direction: DictationDirection

    @field_validator("vocabulary_id")
    @classmethod
    def validate_vocabulary_id(cls, v: int):
        if v < 1:
            raise ValueError("Идентификатор словаря должен быть больше или равен 1")
        return v

    @field_validator("n_correct")
    @classmethod
    def validate_n_correct(cls, v: int):
        if v < 0:
            raise ValueError(
                "Количество правильный ответов должно быть больше или равно 0"
            )
        return v


class DictationDetail(BaseModel):
    dictation_id: int = Field(ge=1)
    vocabulary_id: int = Field(ge=1)
    n_correct: int = Field(ge=0)
    passed_at: datetime
