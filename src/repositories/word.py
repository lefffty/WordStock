from sqlalchemy import select, RowMapping
from sqlalchemy.orm import Session

from typing import Sequence

from src.models import Word
from src.models.word import Word as WordModel
from src.schemas.word import WordCreate

from src.core.exceptions import WordTextUniqueConstraintError
from src.core.errors import WORD_TEXT_UNIQUE_ERROR_MSG


class WordRepository:
    def __init__(self, session: Session):
        self._session = session

    def create(self, data: WordCreate) -> WordModel:
        """
        Создаёт новое слово в базе данных.

        Аргументы:
            data (WordCreate): Схема с полем "text" (текст слова).

        Возвращает:
            WordModel: Созданный объект слова с заполненными полями
                (word_id, text).

        Исключения:
            WordTextUniqueConstraintError: Если слово с таким текстом уже существует.
        """
        existing = self.get_by_text(data.text)

        if existing:
            raise WordTextUniqueConstraintError(
                WORD_TEXT_UNIQUE_ERROR_MSG.format(data.text)
            )

        word = WordModel(**data.model_dump())
        self._session.add(word)
        self._session.commit()
        self._session.refresh(word)
        return word

    def get_by_id(self, word_id: int) -> type[Word] | None:
        """
        Возвращает слово по его идентификатору.

        Аргументы:
            word_id (int): Уникальный идентификатор слова.

        Возвращает:
            WordModel | None: Объект слова, если найден, иначе None.
        """
        word = (
            self._session.query(WordModel).filter(WordModel.word_id == word_id).first()
        )
        return word

    def get_by_text(self, text: str) -> WordModel | None:
        """
        Возвращает слово по его текстовому значению (точное совпадение).

        Аргументы:
            text (str): Текст слова для поиска.

        Возвращает:
            WordModel | None: Объект слова, если найден, иначе None.
        """
        word = self._session.execute(select(WordModel).where(WordModel.text == text))
        return word.scalars().first()

    def list(self) -> Sequence[RowMapping]:
        """
        Возвращает список всех слов, отсортированных по идентификатору.

        Возвращает:
            Sequence[RowMapping]: Список строк, каждая из которых содержит поля:
                - word_id (int)
                - text (str)
        """
        stmt = select(
            WordModel.word_id,
            WordModel.text,
        ).order_by(WordModel.word_id)
        return self._session.execute(stmt).mappings().all()
