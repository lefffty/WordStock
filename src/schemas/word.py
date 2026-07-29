from pydantic import BaseModel, field_validator

from src.core.constants import (
    WORD_TEXT_MAX_LENGTH,
    WORD_TEXT_MIN_LENGTH,
)
from src.core.errors import (
    WORD_MIN_LENGTH_ERROR_MSG,
    WORD_MAX_LENGTH_ERROR_MSG,
)


class WordCreate(BaseModel):
    text: str

    @field_validator("text")
    @classmethod
    def validate_text(cls, v: str) -> str:
        if len(v) < WORD_TEXT_MIN_LENGTH:
            raise ValueError(WORD_MIN_LENGTH_ERROR_MSG)
        elif len(v) > WORD_TEXT_MAX_LENGTH:
            raise ValueError(WORD_MAX_LENGTH_ERROR_MSG)
        return v


class WordListItem(BaseModel):
    text: str
    word_id: int
