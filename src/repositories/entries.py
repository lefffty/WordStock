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
from src.core.errors import (
    WordErrors,
    TranslationErrors,
    VocabularyErrors,
    EntryErrors,
)


class VocabularyEntriesRepository:
    def __init__(
        self,
        session: Session,
    ):
        self._session = session

    def create(self, data: VocabularyEntryCreate) -> VocabularyEntryModel:
        """
        Создает запись в словаре

        Аргументы:
            data (VocabularyEntryCreate): схема с полями "word_id" (идентификатор слова),
                "translation_id" (идентификатор перевода), "vocabulary_id" (идентификатор словаря)

        Возвращает:
            VocabularyEntryModel: созданный объект записи в словаре

        Исключения:
            - WordNotFoundError: Если слова с таким ID не существует
            - TranslationNotFoundError: Если перевода с таким ID не существует
            - VocabularyNotFoundError: Если словаря с таким ID не существует
        """
        word_repo = WordRepository(self._session)
        translation_repo = TranslationRepository(self._session)
        vocabulary_repo = VocabularyRepository(self._session)

        if not word_repo.get_by_id(data.word_id):
            raise WordNotFoundError(WordErrors.NOT_FOUND_ERROR_MSG.format(data.word_id))

        if not translation_repo.get_by_id(data.translation_id):
            raise TranslationNotFoundError(
                TranslationErrors.NOT_FOUND_ERROR_MSG.format(data.translation_id)
            )

        if not vocabulary_repo.get_by_id(data.vocabulary_id):
            raise VocabularyNotFoundError(
                VocabularyErrors.NOT_FOUND_ERROR_MSG.format(data.vocabulary_id)
            )

        entry = VocabularyEntryModel(**data.model_dump())
        self._session.add(entry)
        self._session.commit()
        self._session.refresh(entry)
        return entry

    def update(
        self, entry_id: int, data: VocabularyEntryUpdate
    ) -> VocabularyEntryModel:
        """
        Обновляет запись в словаре

        Аргументы:
            entry_id (int): идентификатор обновляемой записи
            data (VocabularyEntryUpdate): схема с полями "word_id" (идентификатор слова),
                "translation_id" (идентификатор перевода), "vocabulary_id" (идентификатор словаря)

        Возвращает:
            VocabularyEntryModel: обновленный объект записи в словаре

        Исключения:
            - EntryNotFoundError: Если записи с таким ID не существует
            - WordNotFoundError: Если слова с таким ID не существует
            - TranslationNotFoundError: Если перевода слова с таким ID не существует
            - VocabularyNotFoundError: Если словаря с таким ID не существует
        """
        word_repo = WordRepository(self._session)
        translation_repo = TranslationRepository(self._session)
        vocabulary_repo = VocabularyRepository(self._session)

        entry = self.get_entry_by_id(entry_id)

        if not entry:
            raise EntryNotFoundError(EntryErrors.NOT_FOUND_ERROR_MSG.format(entry_id))

        if not word_repo.get_by_id(data.word_id):
            raise WordNotFoundError(WordErrors.NOT_FOUND_ERROR_MSG.format(data.word_id))

        if not translation_repo.get_by_id(data.translation_id):
            raise TranslationNotFoundError(
                TranslationErrors.NOT_FOUND_ERROR_MSG.format(data.translation_id)
            )

        if not vocabulary_repo.get_by_id(data.vocabulary_id):
            raise VocabularyNotFoundError(
                VocabularyErrors.NOT_FOUND_ERROR_MSG.format(data.vocabulary_id)
            )

        entry.word_id = data.word_id
        entry.translation_id = data.translation_id
        entry.vocabulary_id = data.vocabulary_id

        self._session.commit()
        self._session.refresh(entry)
        return entry

    def get_entries_count(self, vocabulary_id: int) -> int:
        """
        Подсчитывает количество записей для заданного словаря

        Аргументы:
            vocabulary_id (int): идентификатор словаря

        Возвращает:
            int: количество записей в словаре
        """
        stms = select(VocabularyEntryModel).where(
            VocabularyEntryModel.vocabulary_id == vocabulary_id
        )
        n_entries = len(self._session.execute(stms).scalars().all())
        return n_entries

    def delete(self, entry_id: int) -> None:
        """
        Удаляет запись в словаре с заданным ID

        Аргументы:
            entry_id (int): идентификатор записи

        Возвращает:
            None

        Исключения:
            - EntryNotFoundError: Если записи с таким ID не существует
        """
        result = self.get_entry_by_id(entry_id)

        if not result:
            raise EntryNotFoundError(EntryErrors.NOT_FOUND_ERROR_MSG.format(entry_id))

        self._session.delete(result)
        self._session.commit()

    def get_entry_by_id(self, entry_id: int) -> VocabularyEntryModel | None:
        """
        Получает запись по заданному ID

        Аргументы:
            entry_id (int): идентификатор записи

        Возвращает:
            VocabularyEntryModel | None: Если запись с заданными идентификаторами существует,
                то возвращает VocabularyEntryModel, иначе - None
        """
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
        """
        Получает запись по идентификаторам компонентов

        Аргументы:
            word_id (int): идентификатор слова
            translation_id (int): идентификатор перевода
            vocabulary_id (int): идентификатор словаря

        Возвращает:
            VocabularyEntryModel | None: Если запись с заданными идентификаторами существует,
                то возвращает VocabularyEntryModel, иначе - None
        """
        stmt = select(VocabularyEntryModel).where(
            VocabularyEntryModel.word_id == word_id,
            VocabularyEntryModel.translation_id == translation_id,
            VocabularyEntryModel.vocabulary_id == vocabulary_id,
        )
        return self._session.execute(stmt).scalars().first()
