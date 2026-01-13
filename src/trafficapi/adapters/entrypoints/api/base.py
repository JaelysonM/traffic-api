from fastapi import APIRouter
from src.trafficapi.adapters.entrypoints.api.v1 import (
    auth,
    user,
    group,
    permission,
    rate_limit,
    accident_processing,
)

api_router = APIRouter(prefix="/v1")

api_router.include_router(
    auth.router, prefix="/auth", tags=["Authentication"]
)


api_router.include_router(
    user.router,
    prefix="/users",
    tags=["Administrator/Users"],
)

api_router.include_router(
    group.router,
    prefix="/groups",
    tags=["Administrator/Groups and Permissions"],
)


api_router.include_router(
    permission.router,
    prefix="/permissions",
    tags=["Administrator/Groups and Permissions"],
)

api_router.include_router(
    rate_limit.router,
    prefix="/rate-limit",
    tags=["System/Rate Limiting"],
)

api_router.include_router(
    accident_processing.router,
    prefix="/accident-processings",
    tags=["Accident Processing"],
)
