from sqlalchemy.orm import Session
from sqlalchemy import select

from schemas.vocabulary import VocabularyCreate as VocabularyCreateSchema
from models.vocabulary import Vocabulary as VocabularyModel


class VocabularyRepository:
    def __init__(self, session: Session):
        self._session = session

    def get_vocabularies_names(self):
        result = self._session.execute(
            select(VocabularyModel).order_by(VocabularyModel.vocabulary_id)
        )
        return [r.name for r in result.scalars().all()]

    def create(self, data: VocabularyCreateSchema):
        vocabularies_names = self.get_vocabularies_names()

        if data.name in vocabularies_names:
            raise ValueError(f"Словарь с таким названием(<{data.name}>) уже существует")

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
        return vocabulary.scalars().first()

    def delete(self, vocabulary_id: int):
        vocabulary = self.get_by_id(vocabulary_id)
        if not vocabulary:
            raise ValueError(f"Словаря с id={vocabulary_id} не существует")
        self._session.delete(vocabulary)
        self._session.commit()
