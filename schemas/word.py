from pydantic import BaseModel, Field

from core.settings import settings


class WordCreate(BaseModel):
    text: str = Field(
        min_length=settings.WORD_TEXT_MIN_LENGTH,
        max_length=settings.WORD_TEXT_MAX_LENGTH,
    )


class WordListItem(BaseModel):
    text: str
    word_id: int
