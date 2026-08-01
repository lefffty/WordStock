from pydantic import BaseModel, Field, field_validator
from typing import List
from datetime import datetime

from src.core.constants import (
    VOCAB_NAME_MAX_LENGTH,
    VOCAB_NAME_MIN_LENGTH,
)
from src.core.errors import (
    VOCAB_MAX_LENGTH_ERROR_MSG,
    VOCAB_MIN_LENGTH_ERROR_MSG,
)


class VocabularyCreate(BaseModel):
    name: str

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str):
        if len(v) < VOCAB_NAME_MIN_LENGTH:
            raise ValueError(VOCAB_MIN_LENGTH_ERROR_MSG)
        if len(v) > VOCAB_NAME_MAX_LENGTH:
            raise ValueError(VOCAB_MAX_LENGTH_ERROR_MSG)
        return v


class VocabularyRename(BaseModel):
    name: str

    @field_validator("name")
    def validate_name(cls, v: str):
        if len(v) < VOCAB_NAME_MIN_LENGTH:
            raise ValueError(VOCAB_MIN_LENGTH_ERROR_MSG)
        if len(v) > VOCAB_NAME_MAX_LENGTH:
            raise ValueError(VOCAB_MAX_LENGTH_ERROR_MSG)
        return v


class VocabularyInitial(BaseModel):
    vocabulary_id: int
    name: str


class VocabularyList(BaseModel):
    vocabulary_id: int
    name: str
    words_count: int
    created_at: datetime


class EntryItem(BaseModel):
    entry_id: int
    word: str
    translation: str


class DictationItem(BaseModel):
    dictation_id: int
    n_correct: int
    passed_at: datetime
    direction: str


class VocabularyDetail(BaseModel):
    vocabulary_id: int
    name: str
    created_at: datetime
    entries: List[EntryItem] = Field(default_factory=list)
    dictations: List[DictationItem] = Field(default_factory=list)


class VocabularyImportReport(BaseModel):
    imported: int
    skipped: int
    errors: List[str] = Field(default_factory=list)


class VocabularyLoadReport(BaseModel):
    vocabulary: VocabularyInitial
    report: VocabularyImportReport


class VocabularyExport(BaseModel):
    file_format: str


class VocabularyExportReport(BaseModel):
    message: str
    file_path: str
