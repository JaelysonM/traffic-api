import os
import uuid
from typing import Union
from datetime import datetime
from src.trafficapi.domain.entities.accident_processing_entity import (
    AccidentProcessingEntity,
    accident_processing_model_factory,
)
from src.trafficapi.domain.dtos.accident_processing import (
    AccidentProcessingCreateInputDto,
    AccidentProcessingOutputDto,
    AccidentProcessingPaginationParams,
    AccidentProcessingPaginationData,
)
from src.trafficapi.domain.dtos.mics import (
    PaginationOptions,
    SuccessResponse,
)
from src.trafficapi.domain.ports.unit_of_works.accident_processing import (
    AccidentProcessingUnitOfWorkInterface,
)
from src.trafficapi.domain.ports.use_cases.accident_processing import (
    AccidentProcessingServiceInterface,
)
from src.trafficapi.domain.ports.services.storage import (
    StorageServiceInterface,
)
from src.trafficapi.domain.ports.services.predictor import (
    PredictorServiceInterface,
)
from src.trafficapi.domain.ports.shared.exceptions import (
    CannotStorageFileException,
    AccidentPredictionException,
)
from src.trafficapi.domain.shared.validators import (
    check_or_get_entity_if_exists,
)


class AccidentProcessingService(
    AccidentProcessingServiceInterface
):
    def __init__(
        self,
        uow: AccidentProcessingUnitOfWorkInterface,
        storage_service: StorageServiceInterface,
        predictor_service: PredictorServiceInterface,
    ):
        self.uow = uow
        self.storage_service = storage_service
        self.predictor_service = predictor_service

    def _process_image(
        self,
        dto: AccidentProcessingCreateInputDto,
        user_id: int,
    ) -> SuccessResponse:
        temp_file_path = None

        try:
            with self.uow:
                image_filename = (
                    f"accidents/{uuid.uuid4()}.jpg"
                )

                image = dto.image

                try:
                    prediction = (
                        self.predictor_service.predict(
                            image.relative_path
                        )
                    )

                except Exception:
                    raise AccidentPredictionException()

                entity = accident_processing_model_factory(
                    image_path=image_filename,
                    result=prediction.get("class", "unknown"),
                    confidence=prediction.get("confidence", 0.0),
                    user_id=user_id,
                    created_at=datetime.now(),
                )

                self.uow.accident_processing.create(entity)
                self.uow.commit()

                try:
                    self.storage_service.upload(
                        content=image.content,
                        path=image_filename,
                        temp_file_path=image.relative_path,
                    )
                except Exception:
                    raise CannotStorageFileException()

                return SuccessResponse(
                    message="Imagem processada com sucesso",
                    code="image_processed",
                    details=prediction,
                )
        finally:
            if temp_file_path and os.path.exists(
                temp_file_path
            ):
                os.remove(temp_file_path)

    def _get_all(
        self,
        params: AccidentProcessingPaginationParams,
    ) -> AccidentProcessingPaginationData:
        with self.uow:
            page = params.page
            page_size = params.page_size
            (
                entities,
                results,
            ) = self.uow.accident_processing.find_all(
                params=params
            )
            pages = (results + page_size - 1) // page_size

            return AccidentProcessingPaginationData(
                data=[
                    AccidentProcessingOutputDto(
                        **entity.to_beautiful_dict(
                            self.storage_service
                        )
                    )
                    for entity in entities
                ],
                options=PaginationOptions(
                    page=page,
                    pages=pages,
                    size=page_size,
                    results=results,
                ),
            )

    def _get_by_id(
        self, id_: int, entity: bool = False
    ) -> Union[
        AccidentProcessingEntity,
        AccidentProcessingOutputDto,
    ]:
        with self.uow:
            entity_obj = check_or_get_entity_if_exists(
                id_=id_,
                repository=self.uow.accident_processing,
                entity_class=AccidentProcessingEntity,
            )

            if entity:
                return entity_obj

            return AccidentProcessingOutputDto(
                **entity_obj.to_beautiful_dict(
                    self.storage_service
                )
            )
