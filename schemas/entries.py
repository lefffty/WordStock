from pydantic import BaseModel


class VocabularyEntryCreate(BaseModel):
    word_id: int
    translation_id: int
    vocabulary_id: int
