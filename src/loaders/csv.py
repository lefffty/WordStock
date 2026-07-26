import csv as lib_csv
import io

from pathlib import Path

from .base import BaseLoader


class CSVLoader(BaseLoader):
    def import_from(self, content: bytes) -> list[dict[str, str]]:
        text = content.decode()
        csvfile = io.StringIO(text)
        result: list[dict[str, str]] = []
        reader = lib_csv.DictReader(csvfile)
        for row in reader:
            if "word" not in row or "translation" not in row:
                raise ValueError("CSV должен содержать колонки 'word' и 'translation'")
            result.append(row)
        return result

    def export_to(self, data: list[dict[str, str]], path: Path):
        with open(path, "w", newline="") as csvfile:
            columns = ["word", "translation"]
            writer = lib_csv.DictWriter(csvfile, fieldnames=columns)
            writer.writerows(data)
