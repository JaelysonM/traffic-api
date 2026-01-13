from abc import ABC, abstractmethod
from typing import Dict


class PredictorServiceInterface(ABC):
    @abstractmethod
    def predict(self, image_path: str) -> Dict:
        raise NotImplementedError
