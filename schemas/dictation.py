from pydantic import BaseModel, Field


class DictationCreate(BaseModel):
    vocabulary_id: int
    n_correct: int = Field(ge=0)
