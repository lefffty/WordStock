import json
import uuid

from fastapi import UploadFile, HTTPException, status

from src.schemas.vocabulary import VocabularyCreate
from src.repositories.vocabulary import VocabularyRepository


class VocabularyService:
    def __init__(self, vocabulary_repository: VocabularyRepository):
        self._repo = vocabulary_repository

    async def import_vocabulary(self, vocabulary_id: int, file: UploadFile):
        data = await self.parse_json(file)
        return self._repo.import_data(vocabulary_id, data)

    async def load_vocabulary(self, file: UploadFile):
        data = await self.parse_json(file)

        name = self.get_vocabulary_name(file.filename)
        voc_data = VocabularyCreate(name=name)

        return self._repo.load(voc_data, data)

    @staticmethod
    def get_vocabulary_name(filename: str | None) -> str:
        return filename.split(".")[0] if filename else f"imported_{uuid.uuid4()}"

    @staticmethod
    async def parse_json(file: UploadFile) -> list[dict]:
        """
        Проверяет MIME-тип, читает файл, парсит JSON и проверяет,
        что корневой элемент — список объектов.

        Возвращает список словарей или выбрасывает HTTPException.
        """
        if file.content_type != "application/json":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Файл должен быть формата JSON",
            )

        try:
            content = await file.read()
            if not content:
                raise ValueError("Файл пуст")
            data = json.loads(content.decode("utf-8"))
            if not isinstance(data, list):
                raise ValueError("Ожидается массив объектов")
            return data
        except json.JSONDecodeError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Некорректный JSON: {str(e)}",
            )
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e),
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Ошибка обработки файла: {str(e)}",
            )
