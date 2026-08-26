from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from src.core.constants import TranslationConsts
from src.models.base import Base


class Translation(Base):
    __tablename__ = "translation"

    translation_id = Column(Integer, primary_key=True, autoincrement=True)
    text = Column(String(TranslationConsts.TEXT_MAX_LENGTH), unique=True, nullable=False)

    entries = relationship(
        "VocabularyEntry", back_populates="translation", cascade="all, delete-orphan"
    )
