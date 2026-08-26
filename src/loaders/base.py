from abc import ABCMeta, abstractmethod

from pathlib import Path
from typing import Any


class BaseLoader(metaclass=ABCMeta):
    @abstractmethod
    def import_from(self, content: bytes):
        pass

    @abstractmethod
    def export_to(self, data: Any, path: Path):
        pass
