from sqlalchemy.orm import Session
from sqlalchemy import select

from src.schemas.translation import TranslationCreate
from src.models.translation import Translation as TranslationModel

from src.core.exceptions import TranslationTextUniqueConstraintError
from src.core.errors import TRANSLATION_TEXT_UNIQUE_ERROR_MSG


class TranslationRepository:
    def __init__(self, session: Session):
        self._session = session

    def get_by_text(self, text: str) -> TranslationModel | None:
        """
        Возвращает перевод по его текстовому значению.

        Аргументы:
            text (str): Текст перевода для поиска (точное совпадение).

        Возвращает:
            TranslationModel | None: Объект перевода, если найден, иначе None.
        """
        translation = self._session.execute(
            select(TranslationModel).where(TranslationModel.text == text)
        )
        return translation.scalars().first()

    def get_by_id(self, translation_id: int) -> TranslationModel | None:
        """
        Возвращает перевод по его идентификатору.

        Аргументы:
            translation_id (int): Уникальный идентификатор перевода.

        Возвращает:
            TranslationModel | None: Объект перевода, если найден, иначе None.
        """
        translation = self._session.execute(
            select(TranslationModel).where(
                TranslationModel.translation_id == translation_id
            )
        )
        return translation.scalars().first()

    def create(self, data: TranslationCreate):
        """
        Создаёт новый перевод в базе данных.

        Аргументы:
            data (TranslationCreate): Схема с полем "text" (текст перевода).

        Возвращает:
            TranslationModel: Созданный объект перевода с заполненными полями
                (translation_id, text).

        Исключения:
            TranslationTextUniqueConstraintError: Если перевод с таким текстом уже существует
                (при наличии уникального ограничения).
        """
        existing = self.get_by_text(data.text)

        if existing:
            raise TranslationTextUniqueConstraintError(
                TRANSLATION_TEXT_UNIQUE_ERROR_MSG.format(data.text)
            )

        translation = TranslationModel(**data.model_dump())
        self._session.add(translation)
        self._session.commit()
        self._session.refresh(translation)
        return translation

    def list(self):
        """
        Возвращает список всех переводов, отсортированных по идентификатору.

        Возвращает:
            List[Dict[str, Any]]: Список словарей, каждый из которых содержит поля:
                - translation_id (int)
                - text (str)
        """
        stmt = select(
            TranslationModel.translation_id,
            TranslationModel.text,
        ).order_by(TranslationModel.translation_id)
        return self._session.execute(stmt).mappings().all()
