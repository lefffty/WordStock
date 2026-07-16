from pydantic import BaseModel, Field

from core.constants import (
    TRANSLATION_TEXT_MAX_LENGTH,
    TRANSLATION_TEXT_MIN_LENGTH
)


class TranslationCreate(BaseModel):
    text: str = Field(
        min_length=TRANSLATION_TEXT_MIN_LENGTH,
        max_length=TRANSLATION_TEXT_MAX_LENGTH,
    )


class TranslationListItem(BaseModel):
    translation_id: int
    text: str
