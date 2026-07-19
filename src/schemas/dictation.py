from pydantic import BaseModel, Field

from datetime import datetime

from src.models.dictation import DictationDirection


class DictationCreate(BaseModel):
    vocabulary_id: int = Field(ge=1)
    n_correct: int = Field(ge=0)
    direction: DictationDirection


class DictationDetail(BaseModel):
    dictation_id: int = Field(ge=1)
    vocabulary_id: int = Field(ge=1)
    n_correct: int = Field(ge=0)
    passed_at: datetime
