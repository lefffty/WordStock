from pydantic import BaseModel


class TranslationCreate(BaseModel):
    text: str
