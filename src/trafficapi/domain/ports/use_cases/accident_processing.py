import abc
from typing import Union
from src.trafficapi.domain.entities.accident_processing_entity import (
    AccidentProcessingEntity,
)
from src.trafficapi.domain.dtos.accident_processing import (
    AccidentProcessingCreateInputDto,
    AccidentProcessingOutputDto,
    AccidentProcessingPaginationParams,
    AccidentProcessingPaginationData,
)
from src.trafficapi.domain.dtos.mics import SuccessResponse


class AccidentProcessingServiceInterface(abc.ABC):
    def process_image(
        self,
        dto: AccidentProcessingCreateInputDto,
        user_id: int,
    ) -> SuccessResponse:
        return self._process_image(dto, user_id)

    def get_all(
        self,
        params: AccidentProcessingPaginationParams,
    ) -> AccidentProcessingPaginationData:
        return self._get_all(params=params)

    def get_by_id(
        self, id_: int, entity: bool = False
    ) -> Union[
        AccidentProcessingEntity,
        AccidentProcessingOutputDto,
    ]:
        return self._get_by_id(id_, entity)

    @abc.abstractmethod
    def _process_image(
        self,
        dto: AccidentProcessingCreateInputDto,
        user_id: int,
    ) -> AccidentProcessingOutputDto:
        raise NotImplementedError

    @abc.abstractmethod
    def _get_all(
        self,
        params: AccidentProcessingPaginationParams,
    ) -> AccidentProcessingPaginationData:
        raise NotImplementedError

    @abc.abstractmethod
    def _get_by_id(
        self, id_: int, entity: bool = False
    ) -> Union[
        AccidentProcessingEntity,
        AccidentProcessingOutputDto,
    ]:
        raise NotImplementedError
