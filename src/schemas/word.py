from pydantic import BaseModel, field_validator

from src.core.constants import WordConsts
from src.core.errors import WordErrors


class WordCreate(BaseModel):
    text: str

    @field_validator("text")
    @classmethod
    def validate_text(cls, v: str) -> str:
        if len(v) < WordConsts.TEXT_MIN_LENGTH:
            raise ValueError(WordErrors.MIN_LENGTH_ERROR_MSG)
        elif len(v) > WordConsts.TEXT_MAX_LENGTH:
            raise ValueError(WordErrors.MAX_LENGTH_ERROR_MSG)
        return v


class WordListItem(BaseModel):
    text: str
    word_id: int
