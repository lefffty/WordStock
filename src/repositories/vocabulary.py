from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select, Sequence, func

from typing import Any

from src.schemas.entries import VocabularyEntryCreate
from src.schemas.translation import TranslationCreate
from src.schemas.vocabulary import VocabularyCreate as VocabularyCreateSchema

from src.models.vocabulary import Vocabulary as VocabularyModel
from src.models.entries import VocabularyEntry as VocabularyEntryModel

from src.core.exceptions import (
    VocabularyNotFoundError,
    VocabularyNameNotUniqueError,
)
from src.core.errors import VocabularyErrors
from src.schemas.word import WordCreate


class VocabularyRepository:
    def __init__(self, session: Session):
        self._session = session

    def get_vocabularies_names(self):
        """
        Возвращает список названий всех словарей, отсортированных по идентификатору.

        Возвращает:
            List[str]: Список строк с названиями словарей.
        """
        result = self._session.execute(
            select(VocabularyModel).order_by(VocabularyModel.vocabulary_id)
        )
        return [r.name for r in result.scalars().all()]

    def list(self, search_value: str | None) -> Sequence[Any]:
        """
        Возвращает список всех словарей с количеством слов в каждом.

        Возвращает:
            Sequence[RowMapping]: Список строк, каждая из которых содержит поля:
                - vocabulary_id (int)
                - name (str)
                - created_at (datetime)
                - words_count (int) – количество записей (слов) в словаре.
        """
        stmt = (
            select(
                VocabularyModel.vocabulary_id,
                VocabularyModel.name,
                VocabularyModel.created_at,
                func.count(VocabularyEntryModel.entry_id).label("words_count"),
            )
            .join(
                VocabularyEntryModel,
                VocabularyModel.vocabulary_id == VocabularyEntryModel.vocabulary_id,
                isouter=True,
            )
            .group_by(VocabularyModel.vocabulary_id)
        )
        if search_value:
            stmt = stmt.filter(VocabularyModel.name.contains(search_value))
        return self._session.execute(stmt).mappings().all()

    def create(self, data: VocabularyCreateSchema):
        """
        Создаёт новый словарь в базе данных.

        Аргументы:
            data (VocabularyCreateSchema): Схема с полем "name" (название словаря).

        Возвращает:
            VocabularyModel: Созданный объект словаря с заполненными полями
                (vocabulary_id, name, created_at).

        Исключения:
            VocabularyNameNotUniqueError: Если словарь с таким названием уже существует.
        """
        vocabularies_names = self.get_vocabularies_names()

        if data.name in vocabularies_names:
            raise VocabularyNameNotUniqueError(
                VocabularyErrors.NOT_UNIQUE_NAME_ERROR.format(data.name)
            )

        vocabulary = VocabularyModel(**data.model_dump())
        self._session.add(vocabulary)
        self._session.commit()
        self._session.refresh(vocabulary)
        return vocabulary

    def get_by_id(self, vocabulary_id: int) -> VocabularyModel | None:
        """
        Возвращает словарь по его идентификатору.

        Аргументы:
            vocabulary_id (int): Уникальный идентификатор словаря.

        Возвращает:
            VocabularyModel | None: Объект словаря, если найден, иначе None.
        """
        vocabulary = self._session.execute(
            select(VocabularyModel).where(
                VocabularyModel.vocabulary_id == vocabulary_id
            )
        )
        return vocabulary.scalar()

    def get_export_version(self, vocabulary_id: int) -> tuple[str, list[dict]]:
        stmt = (
            select(VocabularyModel)
            .options(
                selectinload(VocabularyModel.entries).selectinload(
                    VocabularyEntryModel.word
                ),
                selectinload(VocabularyModel.entries).selectinload(
                    VocabularyEntryModel.translation
                ),
            )
            .where(VocabularyModel.vocabulary_id == vocabulary_id)
        )

        vocabulary = self._session.execute(stmt).scalar_one_or_none()

        if not vocabulary:
            raise VocabularyNotFoundError(
                VocabularyErrors.NOT_FOUND_ERROR_MSG.format(vocabulary_id)
            )

        return (
            vocabulary.name,
            [
                {
                    "word": e.word.text,
                    "translation": e.translation.text,
                }
                for e in vocabulary.entries
            ],
        )

    def get(self, vocabulary_id: int) -> dict | None:
        """
        Возвращает полную информацию о словаре, включая его записи (слова и переводы)
        и историю диктантов.

        Аргументы:
            vocabulary_id (int): Идентификатор словаря.

        Возвращает:
            dict: Словарь с полями:
                - vocabulary_id (int)
                - name (str)
                - created_at (datetime)
                - entries (list[dict]) – список записей, каждая с полями entry_id, word, translation.
                - dictations (list[dict]) – список диктантов с полями dictation_id, n_correct, passed_at.

        Исключения:
            VocabularyNotFoundError: Если словарь с указанным ID не найден.
        """
        stmt = (
            select(VocabularyModel)
            .options(
                selectinload(VocabularyModel.entries).selectinload(
                    VocabularyEntryModel.word
                ),
                selectinload(VocabularyModel.entries).selectinload(
                    VocabularyEntryModel.translation
                ),
                selectinload(VocabularyModel.dictations),
            )
            .where(VocabularyModel.vocabulary_id == vocabulary_id)
        )
        vocabulary = self._session.execute(stmt).scalar_one_or_none()

        if not vocabulary:
            raise VocabularyNotFoundError(
                VocabularyErrors.NOT_FOUND_ERROR_MSG.format(vocabulary_id)
            )

        return {
            "vocabulary_id": vocabulary.vocabulary_id,
            "name": vocabulary.name,
            "created_at": vocabulary.created_at,
            "entries": [
                {
                    "entry_id": e.entry_id,
                    "word": e.word.text,
                    "translation": e.translation.text,
                }
                for e in vocabulary.entries
            ],
            "dictations": [
                {
                    "dictation_id": d.dictation_id,
                    "n_correct": d.n_correct,
                    "passed_at": d.passed_at,
                    "direction": d.direction.display_name,
                }
                for d in vocabulary.dictations
            ],
        }

    def delete(self, vocabulary_id: int):
        """
        Удаляет словарь по идентификатору, включая все связанные записи и диктанты
        (каскадное удаление на уровне базы данных или через настройки отношений).

        Аргументы:
            vocabulary_id (int): Идентификатор словаря для удаления.

        Исключения:
            VocabularyNotFoundError: Если словарь с указанным ID не найден.
        """
        vocabulary = self.get_by_id(vocabulary_id)
        if not vocabulary:
            raise VocabularyNotFoundError(
                VocabularyErrors.NOT_FOUND_ERROR_MSG.format(vocabulary_id)
            )
        self._session.delete(vocabulary)
        self._session.commit()

    def rename(self, vocabulary_id: int, name: str):
        """
        Изменяет название словаря на новое.

        Аргументы:
            vocabulary_id (int): Идентификатор словаря.
            name (str): Новое название словаря.

        Возвращает:
            VocabularyModel: Обновлённый объект словаря.

        Исключения:
            VocabularyNotFoundError: Если словарь с указанным ID не найден.
            VocabularyNameNotUniqueError: Если новое название уже занято другим словарём.
        """
        vocabulary = self.get_by_id(vocabulary_id)

        if not vocabulary:
            raise VocabularyNotFoundError(
                VocabularyErrors.NOT_FOUND_ERROR_MSG.format(vocabulary_id)
            )

        if name == vocabulary.name:
            return vocabulary

        vocabularies_names = self.get_vocabularies_names()

        if name in vocabularies_names:
            raise VocabularyNameNotUniqueError(VocabularyErrors.NOT_UNIQUE_NAME_ERROR.format(name))

        vocabulary.name = name
        self._session.commit()
        self._session.refresh(vocabulary)
        return vocabulary

    def import_data(self, vocabulary_id: int, data: list[dict]) -> dict:
        """
        Импортирует список пар (слово, перевод) в указанный словарь.
        Для каждой пары проверяется существование слова и перевода в базе;
        при отсутствии они создаются. Если запись уже существует в словаре, она пропускается.

        Аргументы:
            vocabulary_id (int): Идентификатор словаря, в который производится импорт.
            data (list[dict]): Список словарей, каждый с ключами "word" и "translation".

        Возвращает:
            dict: Отчёт об импорте с полями:
                - imported (int) – количество успешно добавленных записей.
                - skipped (int) – количество пропущенных (уже существующих) записей.
                - errors (list[str]) – список ошибок, возникших в процессе импорта.

        Исключения:
            VocabularyNotFoundError: Если словарь с указанным ID не найден.
        """
        vocabulary = self.get_by_id(vocabulary_id)

        if not vocabulary:
            raise VocabularyNotFoundError(
                VocabularyErrors.NOT_FOUND_ERROR_MSG.format(vocabulary_id)
            )

        from src.repositories.word import WordRepository
        from src.repositories.translation import TranslationRepository
        from src.repositories.entries import VocabularyEntriesRepository

        imported = 0
        skipped = 0
        errors = []

        word_repo = WordRepository(self._session)
        translation_repo = TranslationRepository(self._session)
        entries_repo = VocabularyEntriesRepository(self._session)

        for idx, item in enumerate(data):
            word_text = item.get("word")
            translation_text = item.get("translation")
            if not (word_text and translation_text):
                errors.append(f"Строка {idx + 1}: отсутствует слово или перевод")
                continue

            word = word_repo.get_by_text(word_text)
            if not word:
                try:
                    word = word_repo.create(WordCreate(text=word_text))
                except Exception as e:
                    errors.append(
                        f"Строка {idx + 1}: ошибка создания слова '{word_text}': {str(e)}"
                    )
                    continue

            translation = translation_repo.get_by_text(translation_text)
            if not translation:
                try:
                    translation = translation_repo.create(
                        TranslationCreate(text=translation_text)
                    )
                except Exception as e:
                    errors.append(
                        f"Строка {idx + 1}: ошибка создания перевода '{translation_text}': {str(e)}"
                    )
                    continue

            entry = entries_repo.get_entry_by_components_ids(
                word_id=word.word_id,
                translation_id=translation.translation_id,
                vocabulary_id=vocabulary_id,
            )
            if entry:
                skipped += 1
                continue

            try:
                data = VocabularyEntryCreate(
                    word_id=word.word_id,
                    vocabulary_id=vocabulary_id,
                    translation_id=translation.translation_id,
                )
                entries_repo.create(data)
                imported += 1
            except Exception as e:
                errors.append(f"Строка {idx + 1}: ошибка создания записи: {str(e)}")

        return {
            "imported": imported,
            "skipped": skipped,
            "errors": errors,
        }

    def load(self, voc_data: VocabularyCreateSchema, data: list[dict]):
        """
        Создаёт новый словарь на основе переданных данных и сразу импортирует в него пары слов.

        Аргументы:
            voc_data (VocabularyCreateSchema): Схема с названием нового словаря.
            data (list[dict]): Список пар (word, translation) для импорта.

        Возвращает:
            dict: Словарь с полями:
                - vocabulary (VocabularyModel) – созданный объект словаря.
                - report (dict) – отчёт об импорте (см. import_data).

        Исключения:
            VocabularyNameNotUniqueError: Если словарь с таким названием уже существует.
            (Другие исключения могут быть проброшены из методов create и import_data.)
        """
        vocabulary = self.create(voc_data)
        report = self.import_data(vocabulary_id=vocabulary.vocabulary_id, data=data)
        return {
            "vocabulary": {
                "vocabulary_id": vocabulary.vocabulary_id,
                "name": vocabulary.name,
            },
            "report": report,
        }
