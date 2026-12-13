from abc import ABC, abstractmethod
from pathlib import Path


class BaseTTS(ABC):

    @abstractmethod
    def load(self) -> None:
        pass

    @abstractmethod
    def unload(self) -> None:
        pass

    @abstractmethod
    def generate(
        self,
        text: str,
        output_path: str | Path,
        voice: str,
        speed: float = 1.0
    ) -> dict:
        pass