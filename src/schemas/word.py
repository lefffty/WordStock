from pydantic import BaseModel, Field

from src.core.constants import WORD_TEXT_MAX_LENGTH, WORD_TEXT_MIN_LENGTH


class WordCreate(BaseModel):
    text: str = Field(
        min_length=WORD_TEXT_MIN_LENGTH,
        max_length=WORD_TEXT_MAX_LENGTH,
    )


class WordListItem(BaseModel):
    text: str
    word_id: int
