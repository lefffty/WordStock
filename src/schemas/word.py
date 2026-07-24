from pydantic import BaseModel, field_validator

from src.core.constants import WORD_TEXT_MAX_LENGTH, WORD_TEXT_MIN_LENGTH


class WordCreate(BaseModel):
    text: str

    @field_validator("text")
    @classmethod
    def validate_text(cls, v: str) -> str:
        if len(v) < WORD_TEXT_MIN_LENGTH:
            raise ValueError(
                f"Длина слова не должна быть меньше {WORD_TEXT_MIN_LENGTH} симв."
            )
        elif len(v) > WORD_TEXT_MAX_LENGTH:
            raise ValueError(
                f"Длина слова не должна быть больше {WORD_TEXT_MAX_LENGTH} симв."
            )
        return v


class WordListItem(BaseModel):
    text: str
    word_id: int
