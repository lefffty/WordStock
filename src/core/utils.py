import sys
import os


def resource_path(relative_path):
    """Возвращает абсолютный путь к файлу, корректно работающий как в разработке, так и в собранном .exe."""
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.abspath("")
    return os.path.join(base_path, relative_path)
