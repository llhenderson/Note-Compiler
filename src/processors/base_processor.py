from abc import ABC, abstractmethod

from src.documents.models import Document


class BaseProcessor(ABC):
    name = "BaseProcessor"

    @abstractmethod
    def process(self, file_path: str, course: str) -> Document:
        raise NotImplementedError