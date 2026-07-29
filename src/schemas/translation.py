from pydantic import BaseModel, field_validator

from src.core.constants import (
    TRANSLATION_TEXT_MAX_LENGTH,
    TRANSLATION_TEXT_MIN_LENGTH,
)
from src.core.errors import (
    TRANSLATION_MAX_LENGTH_ERROR_MSG,
    TRANSLATION_MIN_LENGTH_ERROR_MSG,
)


class TranslationCreate(BaseModel):
    text: str

    @field_validator("text")
    @classmethod
    def validate_text(cls, v: str) -> str:
        if len(v) < TRANSLATION_TEXT_MIN_LENGTH:
            raise ValueError(TRANSLATION_MIN_LENGTH_ERROR_MSG)
        elif len(v) > TRANSLATION_TEXT_MAX_LENGTH:
            raise ValueError(TRANSLATION_MAX_LENGTH_ERROR_MSG)
        return v


class TranslationListItem(BaseModel):
    translation_id: int
    text: str
