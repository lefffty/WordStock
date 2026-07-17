from sqlalchemy import select, RowMapping
from sqlalchemy.orm import Session

from typing import Sequence

from src.models import Word
from src.models.word import Word as WordModel
from src.schemas.word import WordCreate


class WordRepository:
    def __init__(self, session: Session):
        self._session = session

    def create(self, data: WordCreate) -> WordModel:
        word = WordModel(**data.model_dump())
        self._session.add(word)
        self._session.commit()
        self._session.refresh(word)
        return word

    def get_by_id(self, word_id: int) -> type[Word] | None:
        word = (
            self._session.query(WordModel).filter(WordModel.word_id == word_id).first()
        )
        return word

    def get_by_text(self, text: str) -> WordModel | None:
        word = self._session.execute(select(WordModel).where(WordModel.text == text))
        return word.scalars().first()

    def list(self) -> Sequence[RowMapping]:
        stmt = select(
            WordModel.word_id,
            WordModel.text,
        ).order_by(WordModel.word_id)
        return self._session.execute(stmt).mappings().all()
