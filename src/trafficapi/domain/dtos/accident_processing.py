from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel
from src.trafficapi.domain.dtos.mics import (
    PaginationData,
    PaginationParams,
    UploadedFile,
)
from src.trafficapi.domain.dtos.users import ReducedUserDto


class AccidentProcessingCreateInputDto(BaseModel):
    image: UploadedFile


class AccidentProcessingOutputDto(BaseModel):
    id: int
    image: str
    result: Literal["not_accident", "moderate", "severe"]
    confidence: float
    created_at: datetime
    user: Optional[ReducedUserDto] = None


class AccidentProcessingPaginationParams(PaginationParams):
    result: Optional[str] = None
    user_id: Optional[int] = None


class AccidentProcessingPaginationData(PaginationData):
    data: list[AccidentProcessingOutputDto]
