from sqlalchemy.orm import Session
from sqlalchemy import select

from typing import List

from schemas.entries import VocabularyEntryCreate
from models.word import Word
from models.translation import Translation
from models.entries import VocabularyEntry as VocabularyEntryModel


class VocabularyEntriesRepository:
    def __init__(self, session: Session):
        self._session = session

    def create(self, data: VocabularyEntryCreate) -> VocabularyEntryModel:
        entry = VocabularyEntryModel(**data.model_dump())
        self._session.add(entry)
        self._session.commit()
        self._session.refresh(entry)
        return entry

    def read(self, vocabulary_id: int) -> List[VocabularyEntryModel] | None:
        result = self._session.execute(
            select(VocabularyEntryModel.entry_id, Word.text, Translation.text)
            .join(Word, VocabularyEntryModel.word_id == Word.word_id)
            .join(
                Translation,
                VocabularyEntryModel.translation_id == Translation.translation_id,
            )
            .where(VocabularyEntryModel.vocabulary_id == vocabulary_id)
        )
        return [r for r in result.scalars().all()]

    def get_entry_by_id(self, entry_id: int) -> VocabularyEntryModel | None:
        return (
            self._session.execute(
                select(VocabularyEntryModel).where(
                    VocabularyEntryModel.entry_id == entry_id
                )
            )
            .scalars()
            .first()
        )

    def delete(self, entry_id: int) -> None:
        result = self.get_entry_by_id(entry_id)
        if not result:
            raise ValueError(f"Записи с id={entry_id} не существует")
        self._session.delete(result)
        self._session.commit()
