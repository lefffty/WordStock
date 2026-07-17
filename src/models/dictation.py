from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    ForeignKey,
    DateTime,
    CheckConstraint,
)
from sqlalchemy.orm import relationship

from src.core.constants import DICTATION_N_CORRECT_DEFAULT
from src.models.base import Base


class Dictation(Base):
    __tablename__ = "dictation"

    dictation_id = Column(Integer, primary_key=True, autoincrement=True)
    vocabulary_id = Column(Integer, ForeignKey("vocabulary.vocabulary_id"))
    passed_at = Column(DateTime, default=datetime.now())
    n_correct = Column(Integer, default=DICTATION_N_CORRECT_DEFAULT)

    vocabulary = relationship("Vocabulary", back_populates="dictations")

    __table_args__ = (
        CheckConstraint("n_correct >= 0", name="check_n_correct_field_value_gte_zero"),
    )
