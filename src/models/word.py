from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from src.core.constants import WORD_TEXT_MAX_LENGTH

from src.models.base import Base


class Word(Base):
    __tablename__ = "word"

    word_id = Column(Integer, primary_key=True, autoincrement=True)
    text = Column(String(WORD_TEXT_MAX_LENGTH), unique=True, nullable=False)

    entries = relationship(
        "VocabularyEntry", back_populates="word", cascade="all, delete-orphan"
    )
