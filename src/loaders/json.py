import json as js

from pathlib import Path

from src.core.errors import FileErrors, JSONErrors

from .base import BaseLoader


class JSONLoader(BaseLoader):
    def import_from(self, content: bytes) -> list[dict[str, str]]:
        if not content:
            raise ValueError(FileErrors.EMPTY_FILE_ERROR_MSG)
        try:
            data = js.loads(content.decode("utf-8"))
        except js.JSONDecodeError:
            raise ValueError(JSONErrors.INCORRECT_FILE_ERROR_MSG)

        if not isinstance(data, list):
            raise ValueError(JSONErrors.EXPECTED_ARRAY_OF_OBJECTS_ERROR_MSG)

        for item in data:
            if not isinstance(item, dict):
                raise ValueError(JSONErrors.OBJECT_IS_NOT_DICT_ERROR_MSG)

            if "word" not in item or "translation" not in item:
                raise ValueError(JSONErrors.DICT_STRUCTURE_ERROR_MSG)

        return data

    def export_to(self, data: list[dict[str, str]], path: Path):
        with open(path, "w", encoding="utf-8") as f:
            js.dump(data, f, indent=4)
