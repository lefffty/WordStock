from sqlalchemy.orm import Session
from sqlalchemy import select, Sequence, func

from typing import Any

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


class VocabularyRepository:
    def __init__(self, session: Session):
        self._session = session

    def get_by_id(self, vocabulary_id: int) -> VocabularyModel | None:
        stmt = select(
            VocabularyModel.vocabulary_id,
        ).where(VocabularyModel.vocabulary_id == vocabulary_id)
        return self._session.execute(stmt).scalar()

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
        vocabulary = self.get_by_id(vocabulary_id)

        if not vocabulary:
            raise VocabularyNotFoundError(f"Словаря с id={vocabulary_id} не существует")

        entries_stmt = (
            select(
                VocabularyModel.vocabulary_id,
                VocabularyModel.name,
                VocabularyModel.created_at,
                WordModel.text.label("word"),
                TranslationModel.text.label("translation"),
            )
            .join(
                VocabularyEntryModel,
                VocabularyModel.vocabulary_id == VocabularyEntryModel.vocabulary_id,
            )
            .join(
                TranslationModel,
                TranslationModel.translation_id == VocabularyEntryModel.translation_id,
            )
            .join(WordModel, WordModel.word_id == VocabularyEntryModel.word_id)
            .where(VocabularyModel.vocabulary_id == vocabulary_id)
        )
        dictations_stmt = select(
            DictationModel.dictation_id,
            DictationModel.n_correct,
            DictationModel.passed_at,
        ).where(DictationModel.vocabulary_id == vocabulary_id)
        entries_rows = self._session.execute(entries_stmt).mappings().all()

        if not entries_rows:
            return {
                "vocabulary_id": vocabulary.vocabulary_id,
                "name": vocabulary.name,
                "created_at": vocabulary.created_at,
            }

        dictation_rows = self._session.execute(dictations_stmt).mappings().all()

        result = {
            "vocabulary_id": entries_rows[0]["vocabulary_id"],
            "name": entries_rows[0]["name"],
            "created_at": entries_rows[0]["created_at"],
            "entries": [
                {"word": r["word"], "translation": r["translation"]}
                for r in entries_rows
            ],
            "dictations": [
                {
                    "dictation_id": r["dictation_id"],
                    "n_correct": r["n_correct"],
                    "passed_at": r["passed_at"],
                }
                for r in dictation_rows
            ],
        }
        return result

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
