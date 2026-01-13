from dependency_injector.wiring import (
    Provide,
    inject,
)
from fastapi import (
    APIRouter,
    Depends,
    File,
    UploadFile,
)
from fastapi.security import HTTPBearer
from src.trafficapi.domain.ports.use_cases.accident_processing import (
    AccidentProcessingServiceInterface,
)
from src.trafficapi.config.containers import Container
from src.trafficapi.domain.dtos.accident_processing import (
    AccidentProcessingCreateInputDto,
    AccidentProcessingOutputDto,
    AccidentProcessingPaginationData,
    AccidentProcessingPaginationParams,
)
from src.trafficapi.domain.dtos.mics import SuccessResponse
from src.trafficapi.adapters.entrypoints.api.shared.permissions import (
    PermissionsDependency,
    And,
    Or,
    IsAdministrator,
    IsAuthenticated,
    HasObjectCreatePermission,
    HasObjectReadPermission,
)
from src.trafficapi.adapters.entrypoints.api.shared.middlewares import (
    get_user,
)
from src.trafficapi.adapters.entrypoints.api.shared.utils import (
    convert_upload_file_to_domain,
)
from src.trafficapi.domain.entities.user_entity import (
    UserEntity,
)

router = APIRouter()
auth_scheme = HTTPBearer()


@router.post(
    "/process",
    response_model=SuccessResponse,
    status_code=201,
    dependencies=[
        Depends(
            PermissionsDependency(
                And(
                    [
                        IsAuthenticated(),
                        Or(
                            [
                                IsAdministrator(),
                                HasObjectCreatePermission(
                                    resource="accident_processing"
                                ),
                            ]
                        ),
                    ]
                )
            )
        ),
        Depends(auth_scheme),
    ],
)
@inject
async def process_image(
    image: UploadFile = File(...),
    user: UserEntity = Depends(get_user),
    service: AccidentProcessingServiceInterface = Depends(
        Provide[Container.accident_processing_service]
    ),
):
    uploaded_file = convert_upload_file_to_domain(image)

    dto = AccidentProcessingCreateInputDto(
        image=uploaded_file
    )
    return service.process_image(dto, user.id)


@router.get(
    "",
    response_model=AccidentProcessingPaginationData,
    dependencies=[
        Depends(
            PermissionsDependency(
                And(
                    [
                        IsAuthenticated(),
                        Or(
                            [
                                IsAdministrator(),
                                HasObjectReadPermission(
                                    resource="accident_processing"
                                ),
                            ]
                        ),
                    ]
                )
            )
        ),
        Depends(auth_scheme),
    ],
)
@inject
def get_all(
    params: AccidentProcessingPaginationParams = Depends(),
    service: AccidentProcessingServiceInterface = Depends(
        Provide[Container.accident_processing_service]
    ),
):
    return service.get_all(params)


@router.get(
    "/{id}",
    response_model=AccidentProcessingOutputDto,
    dependencies=[
        Depends(
            PermissionsDependency(
                And(
                    [
                        IsAuthenticated(),
                        Or(
                            [
                                IsAdministrator(),
                                HasObjectReadPermission(
                                    resource="accident_processing"
                                ),
                            ]
                        ),
                    ]
                )
            )
        ),
        Depends(auth_scheme),
    ],
)
@inject
def get_by_id(
    id: int,
    service: AccidentProcessingServiceInterface = Depends(
        Provide[Container.accident_processing_service]
    ),
):
    return service.get_by_id(id)
