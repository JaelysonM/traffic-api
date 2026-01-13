from typing import Optional, List, Tuple
from src.trafficapi.domain.entities.accident_processing_entity import (
    AccidentProcessingEntity,
)
from src.trafficapi.domain.ports.repositories import (
    BaseWriteableRepositoryInterface,
)
from src.trafficapi.domain.dtos.mics import (
    PaginationParams,
    default_pagination_params,
)


class AccidentProcessingRepositoryInterface(
    BaseWriteableRepositoryInterface
):
    entity = AccidentProcessingEntity

    def find_all(
        self,
        params: Optional[
            PaginationParams
        ] = default_pagination_params,
    ) -> Tuple[List[AccidentProcessingEntity], int]:
        return self._find_all(
            params=params,
        )
