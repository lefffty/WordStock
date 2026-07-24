from pydantic import BaseModel, field_validator

from src.core.constants import TRANSLATION_TEXT_MAX_LENGTH, TRANSLATION_TEXT_MIN_LENGTH


class TranslationCreate(BaseModel):
    text: str

    @field_validator("text")
    @classmethod
    def validate_text(cls, v: str) -> str:
        if len(v) < TRANSLATION_TEXT_MIN_LENGTH:
            raise ValueError(
                f"Длина перевода слова не должна быть меньше {TRANSLATION_TEXT_MIN_LENGTH} симв."
            )
        elif len(v) > TRANSLATION_TEXT_MAX_LENGTH:
            raise ValueError(
                f"Длина перевода слова не должна быть больше {TRANSLATION_TEXT_MAX_LENGTH} симв."
            )
        return v


class TranslationListItem(BaseModel):
    translation_id: int
    text: str
