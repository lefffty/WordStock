from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select, Sequence, func

from typing import Any

from schemas.entries import VocabularyEntryCreate
from schemas.translation import TranslationCreate
from schemas.vocabulary import VocabularyCreate as VocabularyCreateSchema

from models.vocabulary import Vocabulary as VocabularyModel
from models.entries import VocabularyEntry as VocabularyEntryModel
from models.translation import Translation as TranslationModel
from models.word import Word as WordModel
from models.dictation import Dictation as DictationModel

from core.exceptions import (
    VocabularyNotFoundError,
    VocabularyNameNotUniqueError,
)
from schemas.word import WordCreate


class VocabularyRepository:
    def __init__(self, session: Session):
        self._session = session

    def get_vocabularies_names(self):
        result = self._session.execute(
            select(VocabularyModel).order_by(VocabularyModel.vocabulary_id)
        )
        return [r.name for r in result.scalars().all()]

    def list(self) -> Sequence[Any]:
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
        return self._session.execute(stmt).mappings().all()

    def create(self, data: VocabularyCreateSchema):
        vocabularies_names = self.get_vocabularies_names()

        if data.name in vocabularies_names:
            raise VocabularyNameNotUniqueError(
                f"Словарь с таким названием(<{data.name}>) уже существует"
            )

        vocabulary = VocabularyModel(**data.model_dump())
        self._session.add(vocabulary)
        self._session.commit()
        self._session.refresh(vocabulary)
        return vocabulary

    def get_by_id(self, vocabulary_id: int) -> VocabularyModel | None:
        vocabulary = self._session.execute(
            select(VocabularyModel).where(
                VocabularyModel.vocabulary_id == vocabulary_id
            )
        )
        return vocabulary.scalar()

    def get(self, vocabulary_id: int) -> dict | None:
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
            raise VocabularyNotFoundError(f"Словаря с id={vocabulary_id} не существует")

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
                }
                for d in vocabulary.dictations
            ],
        }

    def delete(self, vocabulary_id: int):
        vocabulary = self.get_by_id(vocabulary_id)
        if not vocabulary:
            raise VocabularyNotFoundError(f"Словаря с id={vocabulary_id} не существует")
        self._session.delete(vocabulary)
        self._session.commit()

    def rename(self, vocabulary_id: int, name: str):
        vocabulary = self.get_by_id(vocabulary_id)

        if not vocabulary:
            raise VocabularyNotFoundError(f"Словаря с id={vocabulary_id} не существует")

        vocabularies_names = self.get_vocabularies_names()

        if name == vocabulary.name:
            return vocabulary

        if name in vocabularies_names:
            raise VocabularyNameNotUniqueError(
                f"Словарь с таким названием(<{name}>) уже существует"
            )

        vocabulary.name = name
        self._session.commit()
        self._session.refresh(vocabulary)
        return vocabulary

    def import_data(self, vocabulary_id: int, data: list[dict]) -> dict:
        vocabulary = self.get_by_id(vocabulary_id)

        if not vocabulary:
            raise VocabularyNotFoundError(f"Словаря с id={vocabulary_id} не существует")

        from repositories.word import WordRepository
        from repositories.translation import TranslationRepository
        from repositories.entries import VocabularyEntriesRepository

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
        vocabulary = self.create(voc_data)
        report = self.import_data(vocabulary_id=vocabulary.vocabulary_id, data=data)
        return {
            "vocabulary": vocabulary,
            "report": report,
        }
