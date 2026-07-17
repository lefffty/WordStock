from sqlalchemy.orm import Session
from sqlalchemy import select

from src.schemas.dictation import DictationCreate
from src.repositories.entries import VocabularyEntriesRepository
from src.repositories.vocabulary import VocabularyRepository
from src.models.dictation import Dictation as DictationModel
from src.core.exceptions import (
    VocabularyNotFoundError,
    EmptyVocabularyError,
    InvalidNCorrectError,
    DictationNotFoundError,
)


class DictationRepository:
    def __init__(self, session: Session):
        self._session = session

    def create(self, data: DictationCreate) -> DictationModel:
        entries_repo = VocabularyEntriesRepository(self._session)
        vocabulary_repo = VocabularyRepository(self._session)

        vocabulary_id = data.vocabulary_id

        if not vocabulary_repo.get_by_id(vocabulary_id):
            raise VocabularyNotFoundError(f"Словаря с id={vocabulary_id} не существует")

        n_entries = entries_repo.get_entries_count(vocabulary_id)

        if n_entries == 0:
            raise EmptyVocabularyError(f"Словарь с id={vocabulary_id} пустой")

        n_correct = data.n_correct

        if n_correct > n_entries:
            raise InvalidNCorrectError(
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
            raise DictationNotFoundError(f"Диктанта с id={dictation_id} не существует")

        self._session.delete(dictation)
        self._session.commit()
