from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from core.constants import TRANSLATION_TEXT_MAX_LENGTH
from models.base import Base


class Translation(Base):
    __tablename__ = "translation"

    translation_id = Column(Integer, primary_key=True, autoincrement=True)
    text = Column(
        String(TRANSLATION_TEXT_MAX_LENGTH), unique=True, nullable=False
    )

    entries = relationship(
        "VocabularyEntry", back_populates="translation", cascade="all, delete-orphan"
    )
