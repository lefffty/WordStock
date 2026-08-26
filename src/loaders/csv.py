import csv as lib_csv
import io

from pathlib import Path

from src.core.errors import CSVErrors

from .base import BaseLoader


class CSVLoader(BaseLoader):
    def import_from(self, content: bytes) -> list[dict[str, str]]:
        text = content.decode()
        csvfile = io.StringIO(text)
        result: list[dict[str, str]] = []
        reader = lib_csv.DictReader(csvfile)
        for row in reader:
            if "word" not in row:
                raise ValueError(CSVErrors.WORD_COLUMN_IS_ABSENT_ERROR_MSG)
            if "translation" not in row:
                raise ValueError(CSVErrors.TRANSLATION_COLUMN_IS_ABSENT_ERROR_MSG)
            if not row.get("word").strip():
                raise ValueError(CSVErrors.NONE_WORD_VALUE_ERROR_MSG)
            if not row.get("translation").strip():
                raise ValueError(CSVErrors.NONE_TRANSLATION_VALUE_ERROR_MSG)
            result.append(row)
        return result

    def export_to(self, data: list[dict[str, str]], path: Path):
        with open(path, "w", newline="", encoding="utf-8") as csvfile:
            columns = ["word", "translation"]
            writer = lib_csv.DictWriter(csvfile, fieldnames=columns)
            writer.writerows(data)
