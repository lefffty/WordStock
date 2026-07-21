from pydantic import BaseModel, field_validator


class VocabularyEntryBase(BaseModel):
    word_id: int
    translation_id: int
    vocabulary_id: int

    @field_validator("word_id")
    @classmethod
    def validate_word_id(cls, v: int) -> int:
        if v < 1:
            raise ValueError("Идентификатор слова должен быть больше или равен 1")
        return v

    @field_validator("translation_id")
    @classmethod
    def validate_translation_id(cls, v: int) -> int:
        if v < 1:
            raise ValueError(
                "Идентификатор перевода слова должен быть больше или равен 1"
            )
        return v

    @field_validator("vocabulary_id")
    @classmethod
    def validate_vocabulary_id(cls, v: int) -> int:
        if v < 1:
            raise ValueError("Идентификатор словаря должен быть больше или равен 1")
        return v


class VocabularyEntryCreate(VocabularyEntryBase):
    pass


class VocabularyEntryUpdate(VocabularyEntryBase):
    pass
