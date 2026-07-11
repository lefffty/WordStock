import sys
import os
import json

from fastapi import HTTPException, status, UploadFile


def resource_path(relative_path):
    """Возвращает абсолютный путь к файлу, корректно работающий как в разработке, так и в собранном .exe."""
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


async def parse_json_upload(file: UploadFile) -> list[dict]:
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
