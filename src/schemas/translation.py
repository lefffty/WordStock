from pydantic import BaseModel, field_validator

from src.core.constants import TranslationConsts
from src.core.errors import TranslationErrors


class TranslationCreate(BaseModel):
    text: str

    @field_validator("text")
    @classmethod
    def validate_text(cls, v: str) -> str:
        if len(v) < TranslationConsts.TEXT_MIN_LENGTH:
            raise ValueError(TranslationErrors.MIN_LENGTH_ERROR_MSG)
        elif len(v) > TranslationConsts.TEXT_MAX_LENGTH:
            raise ValueError(TranslationErrors.MAX_LENGTH_ERROR_MSG)
        return v


class TranslationListItem(BaseModel):
    translation_id: int
    text: str
