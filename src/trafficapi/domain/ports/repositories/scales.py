from typing import Optional, List, Tuple
from src.trafficapi.domain.entities import ScaleEntity
from src.trafficapi.domain.ports.repositories import (
    BaseWriteableRepositoryInterface,
)

from src.trafficapi.domain.dtos.mics import (
    PaginationParams,
    default_pagination_params,
)


class ScaleRepositoryInterface(
    BaseWriteableRepositoryInterface
):
    entity = ScaleEntity

    def find_all(
        self,
        params: Optional[
            PaginationParams
        ] = default_pagination_params,
    ) -> Tuple[List[ScaleEntity], int]:
        return self._find_all(
            params=params,
        )
