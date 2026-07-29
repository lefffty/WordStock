import json as js
from pathlib import Path

from .base import BaseLoader


class JSONLoader(BaseLoader):
    def import_from(self, content: bytes) -> list[dict[str, str]]:
        if not content:
            raise ValueError("Файл пуст")
        try:
            data = js.loads(content.decode("utf-8"))
        except js.JSONDecodeError:
            raise ValueError(f"Некорректный JSON")

        if not isinstance(data, list):
            raise ValueError("Ожидается массив объектов")

        for item in data:
            if not isinstance(item, dict):
                raise ValueError("Каждый элемент должен быть словарём")

            if "word" not in item or "translation" not in item:
                raise ValueError(
                    "Каждый объект должен содержать поля 'word' и 'translation'"
                )

        return data

    def export_to(self, data: list[dict[str, str]], path: Path):
        with open(path, "w", encoding="utf-8") as f:
            js.dump(data, f, indent=4)
