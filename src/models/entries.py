from sqlalchemy import Column, Integer, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship

from src.models.base import Base


class VocabularyEntry(Base):
    __tablename__ = "vocabulary_entries"

    entry_id = Column(Integer, primary_key=True, autoincrement=True)
    word_id = Column(Integer, ForeignKey("word.word_id"), nullable=False)
    translation_id = Column(
        Integer, ForeignKey("translation.translation_id"), nullable=False
    )
    vocabulary_id = Column(
        Integer, ForeignKey("vocabulary.vocabulary_id"), nullable=False
    )

    __table_args__ = (
        UniqueConstraint(
            "word_id",
            "translation_id",
            "vocabulary_id",
            name="unique_vocabulary_entry",
        ),
    )

    word = relationship("Word", back_populates="entries")
    translation = relationship("Translation", back_populates="entries")
    vocabulary = relationship("Vocabulary", back_populates="entries")
