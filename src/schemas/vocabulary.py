from pydantic import BaseModel, Field
from typing import List
from datetime import datetime

from src.core.constants import VOCABULARY_NAME_MAX_LENGTH, VOCABULARY_NAME_MIN_LENGTH


class VocabularyCreate(BaseModel):
    name: str = Field(
        min_length=VOCABULARY_NAME_MIN_LENGTH,
        max_length=VOCABULARY_NAME_MAX_LENGTH,
    )


class VocabularyRename(BaseModel):
    name: str = Field(
        min_length=VOCABULARY_NAME_MIN_LENGTH,
        max_length=VOCABULARY_NAME_MAX_LENGTH,
    )


class VocabularyInitial(BaseModel):
    vocabulary_id: int
    name: str
    created_at: datetime


class VocabularyList(BaseModel):
    vocabulary_id: int
    name: str
    words_count: int = Field(ge=0)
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
