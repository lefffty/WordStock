import uuid

from pathlib import Path

from fastapi import UploadFile

from src.core.exceptions import InvalidFileFormat
from src.schemas.vocabulary import VocabularyCreate
from src.repositories.vocabulary import VocabularyRepository
from src.loaders.factory import create_loader

from src.core.settings import settings


class VocabularyService:
    def __init__(self, vocabulary_repository: VocabularyRepository):
        self._repo = vocabulary_repository

    async def import_vocabulary(self, vocabulary_id: int, file: UploadFile):
        format = file.filename.split(".")[1]
        loader = create_loader(format)

        if not loader:
            raise InvalidFileFormat("Неподдерживаемый формат файла")

        content = await file.read()
        data = loader.import_from(content)
        return self._repo.import_data(vocabulary_id, data)

    async def load_vocabulary(self, file: UploadFile):
        format = file.filename.split(".")[1]

        loader = create_loader(format)

        if not loader:
            raise InvalidFileFormat("Неподдерживаемый формат файла")

        content = await file.read()

        data = loader.import_from(content)

        name = self.get_vocabulary_name(file.filename)

        voc_data = VocabularyCreate(name=name)

        return self._repo.load(voc_data, data)

    def export_vocabulary(self, vocabulary_id: int, file_format: str) -> dict:
        curr_path = Path(settings.EXPORT_DIR)

        name, entries = self._repo.get_export_version(vocabulary_id)

        path = self.get_path(curr_path, name, file_format)

        loader = create_loader(file_format)

        if not loader:
            raise InvalidFileFormat(
                "Неподдерживаемый формат файла(поддерживаемые форматы: *.json, *.csv)"
            )

        loader.export_to(entries, path)

        return {
            "message": "Экспорт успешно выполнен",
            "file_path": str(path.relative_to(settings.EXPORT_DIR)),
        }

    @staticmethod
    def get_path(curr_path: Path, name: str, file_format: str):
        return curr_path / f"{name}.{file_format}"

    @staticmethod
    def get_vocabulary_name(filename: str | None) -> str:
        return filename.split(".")[0] if filename else f"imported_{uuid.uuid4()}"
