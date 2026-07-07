from pydantic import BaseModel


class VocabularyCreate(BaseModel):
    name: str
