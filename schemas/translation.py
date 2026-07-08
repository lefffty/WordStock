from pydantic import BaseModel, Field

from core.settings import settings


class TranslationCreate(BaseModel):
    text: str = Field(
        min_length=settings.TRANSLATION_TEXT_MIN_LENGTH,
        max_length=settings.TRANSLATION_TEXT_MAX_LENGTH,
    )


class TranslationListItem(BaseModel):
    translation_id: int
    text: str
