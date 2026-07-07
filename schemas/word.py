from pydantic import BaseModel


class WordCreate(BaseModel):
    text: str
