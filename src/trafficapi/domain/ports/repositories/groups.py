from typing import Optional, List, Tuple
from src.trafficapi.domain.entities import GroupEntity
from src.trafficapi.domain.ports.repositories import (
    BaseWriteableRepositoryInterface,
)
from src.trafficapi.domain.dtos.mics import (
    PaginationParams,
    default_pagination_params,
)


class GroupRepositoryInterface(
    BaseWriteableRepositoryInterface
):
    entity = GroupEntity

    def find_all(
        self,
        params: Optional[
            PaginationParams
        ] = default_pagination_params,
    ) -> Tuple[List[GroupEntity], int]:
        return self._find_all(params=params)
