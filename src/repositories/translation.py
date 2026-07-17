from sqlalchemy.orm import Session
from sqlalchemy import select

from src.schemas.translation import TranslationCreate
from src.models.translation import Translation as TranslationModel


class TranslationRepository:
    def __init__(self, session: Session):
        self._session = session

    def get_by_text(self, text: str) -> TranslationModel | None:
        translation = self._session.execute(
            select(TranslationModel).where(TranslationModel.text == text)
        )
        return translation.scalars().first()

    def get_by_id(self, translation_id: int) -> TranslationModel | None:
        translation = self._session.execute(
            select(TranslationModel).where(
                TranslationModel.translation_id == translation_id
            )
        )
        return translation.scalars().first()

    def create(self, data: TranslationCreate):
        translation = TranslationModel(**data.model_dump())
        self._session.add(translation)
        self._session.commit()
        self._session.refresh(translation)
        return translation

    def list(self):
        stmt = select(
            TranslationModel.translation_id,
            TranslationModel.text,
        ).order_by(TranslationModel.translation_id)
        return self._session.execute(stmt).mappings().all()
