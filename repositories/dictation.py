from sqlalchemy.orm import Session
from sqlalchemy import select

from typing import List

from schemas.dictation import DictationCreate
from models.dictation import Dictation as DictationModel


class DictationRepository:
    def __init__(self, session: Session):
        self._session = session

    def create(self, data: DictationCreate) -> DictationModel:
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

    def read(self) -> List[DictationModel] | None:
        dictations = self._session.execute(
            select(DictationModel).order_by(DictationModel.dictation_id)
        )
        return [d for d in dictations.scalars().all()]
