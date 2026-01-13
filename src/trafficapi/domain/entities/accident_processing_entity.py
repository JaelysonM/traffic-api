from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from src.trafficapi.domain.entities.base import BaseEntity
from src.trafficapi.domain.entities.user_entity import (
    UserEntity,
)
from src.trafficapi.domain.ports.services.storage import (
    StorageServiceInterface,
)


@dataclass
class AccidentProcessingEntity(BaseEntity):
    id: int
    image_path: str
    result: str
    confidence: float
    user_id: int
    created_at: datetime

    user: Optional[UserEntity] = None

    class Meta:
        masculine = True
        verbose = "Processamento de Acidente"
        display_name = "AccidentProcessing"
        name = "accident_processing"
        search = ["result", "image_path"]
        filters = [
            "id",
            "result",
            "user_id",
            "created_at",
        ]
        composite_field = None
        active_field = None
        joins = []

    def to_beautiful_dict(
        self,
        storage_service: StorageServiceInterface = None,
    ):
        data = self.to_dict()
        if self.image_path:
            data["image"] = storage_service.get(
                self.image_path, expires=3600
            )
        return data


def accident_processing_model_factory(
    image_path: str,
    result: str,
    confidence: float,
    user_id: int,
    created_at: datetime = None,
    id: Optional[int] = None,
    user: Optional[UserEntity] = None,
) -> AccidentProcessingEntity:
    if created_at is None:
        created_at = datetime.now()

    return AccidentProcessingEntity(
        id=id,
        image_path=image_path,
        result=result,
        confidence=confidence,
        user_id=user_id,
        created_at=created_at,
        user=user,
    )
