from sqlalchemy.orm import Session
from sqlalchemy import select

from src.repositories.translation import TranslationRepository
from src.repositories.vocabulary import VocabularyRepository
from src.repositories.word import WordRepository

from src.schemas.entries import VocabularyEntryCreate, VocabularyEntryUpdate

from src.models.entries import VocabularyEntry as VocabularyEntryModel

from src.core.exceptions import (
    WordNotFoundError,
    TranslationNotFoundError,
    VocabularyNotFoundError,
    EntryNotFoundError,
)


class VocabularyEntriesRepository:
    def __init__(
        self,
        session: Session,
    ):
        self._session = session

    def create(self, data: VocabularyEntryCreate) -> VocabularyEntryModel:
        word_repo = WordRepository(self._session)
        translation_repo = TranslationRepository(self._session)
        vocabulary_repo = VocabularyRepository(self._session)

        if not word_repo.get_by_id(data.word_id):
            raise WordNotFoundError(f"Слова с id={data.word_id} не существует")

        if not translation_repo.get_by_id(data.translation_id):
            raise TranslationNotFoundError(
                f"Перевода слова с id={data.translation_id} не существует"
            )

        if not vocabulary_repo.get_by_id(data.vocabulary_id):
            raise VocabularyNotFoundError(
                f"Словаря с id={data.vocabulary_id} не существует"
            )

        entry = VocabularyEntryModel(**data.model_dump())
        self._session.add(entry)
        self._session.commit()
        self._session.refresh(entry)
        return entry

    def update(
        self, entry_id: int, data: VocabularyEntryUpdate
    ) -> VocabularyEntryModel:
        word_repo = WordRepository(self._session)
        translation_repo = TranslationRepository(self._session)
        vocabulary_repo = VocabularyRepository(self._session)

        entry = self.get_entry_by_id(entry_id)

        if not entry:
            raise EntryNotFoundError(f"Записи с id={entry_id} не существует")

        if not word_repo.get_by_id(data.word_id):
            raise WordNotFoundError(f"Слова с id={data.word_id} не существует")

        if not translation_repo.get_by_id(data.translation_id):
            raise TranslationNotFoundError(
                f"Перевода слова с id={data.translation_id} не существует"
            )

        if not vocabulary_repo.get_by_id(data.vocabulary_id):
            raise VocabularyNotFoundError(
                f"Словаря с id={data.vocabulary_id} не существует"
            )

        entry.word_id = data.word_id
        entry.translation_id = data.translation_id
        entry.vocabulary_id = data.vocabulary_id

        self._session.commit()
        self._session.refresh(entry)
        return entry

    def get_entries_count(self, vocabulary_id: int) -> int:
        stms = select(VocabularyEntryModel).where(
            VocabularyEntryModel.vocabulary_id == vocabulary_id
        )
        n_entries = len(self._session.execute(stms).scalars().all())
        return n_entries

    def delete(self, entry_id: int) -> None:
        result = self.get_entry_by_id(entry_id)

        if not result:
            raise EntryNotFoundError(f"Записи с id={entry_id} не существует")

        self._session.delete(result)
        self._session.commit()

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

    def get_entry_by_components_ids(
        self, word_id: int, translation_id: int, vocabulary_id: int
    ) -> VocabularyEntryModel | None:
        stmt = select(VocabularyEntryModel).where(
            VocabularyEntryModel.word_id == word_id,
            VocabularyEntryModel.translation_id == translation_id,
            VocabularyEntryModel.vocabulary_id == vocabulary_id,
        )
        return self._session.execute(stmt).scalars().first()
