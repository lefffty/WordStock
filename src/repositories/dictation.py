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
from src.core.errors import (
    DICTATION_NOT_FOUND_ERROR_MSG,
    DICTATION_INVALID_N_CORRECT_ERROR_MSG,
    VOCAB_NOT_FOUND_ERROR_MSG,
    VOCAB_EMPTY_ERROR_MSG,
)


class DictationRepository:
    def __init__(self, session: Session):
        self._session = session

    def create(self, data: DictationCreate) -> DictationModel:
        """
        Создает новый диктант в базе данных

        Аргументы:
            data (DictationCreate): схема с полями "vocabulary_id" (идентификатор слова)
                и "n_correct" (количество правильных ответов)

        Возвращает:
            DictationModel: созданный объект диктанта

        Исключения:
            - VocabularyNotFoundError: Если словаря с таким ID не существует
            - EmptyVocabularyError: Если словарь пустой
            - InvalidNCorrectError: Если указано неправильное количество правильных ответов больше, чем количество слов в словаре
        """
        entries_repo = VocabularyEntriesRepository(self._session)
        vocabulary_repo = VocabularyRepository(self._session)

        vocabulary_id = data.vocabulary_id

        if not vocabulary_repo.get_by_id(vocabulary_id):
            raise VocabularyNotFoundError(
                VOCAB_NOT_FOUND_ERROR_MSG.format(vocabulary_id)
            )

        n_entries = entries_repo.get_entries_count(vocabulary_id)

        if n_entries == 0:
            raise EmptyVocabularyError(VOCAB_EMPTY_ERROR_MSG.format(vocabulary_id))

        n_correct = data.n_correct

        if n_correct > n_entries:
            raise InvalidNCorrectError(
                DICTATION_INVALID_N_CORRECT_ERROR_MSG.format(n_correct, n_entries)
            )

        dictation = DictationModel(**data.model_dump())
        self._session.add(dictation)
        self._session.commit()
        self._session.refresh(dictation)
        return dictation

    def get_by_id(self, dictation_id: int) -> DictationModel | None:
        """
        Получает диктант по ID

        Аргументы:
            dictation_id (int): идентификатор диктанта

        Возвращает:
            DictationModel | None: Возвращает DictationModel если запись с заданным ID был найден, None - если нет
        """
        dictation = self._session.execute(
            select(DictationModel).where(DictationModel.dictation_id == dictation_id)
        )
        return dictation.scalars().first()

    def delete(self, dictation_id: int) -> None:
        """
        Удаляет словарь с выбранным ID

        Аргументы:
            dictation_id (int): идентификатор диктанта

        Возвращает:
            None

        Исключения:
            DictationNotFoundError: Если диктанта с таким ID не существует
        """
        dictation = self.get_by_id(dictation_id)

        if not dictation:
            raise DictationNotFoundError(
                DICTATION_NOT_FOUND_ERROR_MSG.format(dictation_id)
            )

        self._session.delete(dictation)
        self._session.commit()
