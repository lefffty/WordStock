from datetime import datetime

from sqlalchemy import (
    Integer,
    String,
    DateTime,
    Column,
)
from sqlalchemy.orm import relationship

from core.constants import VOCABULARY_NAME_MAX_LENGTH

from models.base import Base


class Vocabulary(Base):
    __tablename__ = "vocabulary"

    vocabulary_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(
        String(VOCABULARY_NAME_MAX_LENGTH), unique=True, nullable=False
    )
    created_at = Column(DateTime, default=datetime.now, nullable=False)

    dictations = relationship(
        "Dictation", back_populates="vocabulary", cascade="all, delete-orphan"
    )
    entries = relationship(
        "VocabularyEntry", back_populates="vocabulary", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Vocabulary {self.name}>"
