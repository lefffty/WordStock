from pydantic import BaseModel, Field


class VocabularyEntryCreate(BaseModel):
    word_id: int = Field(ge=1)
    translation_id: int = Field(ge=1)
    vocabulary_id: int = Field(ge=1)


class VocabularyEntryUpdate(BaseModel):
    word_id: int = Field(ge=1)
    translation_id: int = Field(ge=1)
    vocabulary_id: int = Field(ge=1)
