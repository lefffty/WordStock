from sqlalchemy.orm import Session
from sqlalchemy import select

from typing import List

from schemas.dictation import DictationCreate
from models.dictation import Dictation as DictationModel
from models.entries import VocabularyEntry


class DictationRepository:
    def __init__(self, session: Session):
        self._session = session

    def create(self, data: DictationCreate) -> DictationModel:
        vocabulary_id = data.vocabulary_id

        stms = select(VocabularyEntry).where(
            VocabularyEntry.vocabulary_id == vocabulary_id
        )

        entries = self._session.execute(stms).scalars().all()
        n_entries = len(entries)

        if not entries:
            raise ValueError(f"Словарь с id={vocabulary_id} пустой")

        n_correct = data.n_correct

        if n_correct > n_entries:
            raise ValueError(
                f"Количество правильных ответов не должно превышать количество слов в словаре (сейчас: {n_correct} > {n_entries})"
            )

        dictation = DictationModel(**data.model_dump())
        self._session.add(dictation)
        self._session.commit()
        self._session.refresh(dictation)
        return dictation

    def get_by_id(self, dictation_id: int) -> DictationModel | None:
        dictation = self._session.execute(
            select(DictationModel).where(DictationModel.dictation_id == dictation_id)
        )
        return dictation.scalars().first()

    def delete(self, dictation_id: int) -> None:
        dictation = self.get_by_id(dictation_id)

        if not dictation:
            raise ValueError(f"Диктанта с id={dictation_id} не существует")

        self._session.delete(dictation)
        self._session.commit()
