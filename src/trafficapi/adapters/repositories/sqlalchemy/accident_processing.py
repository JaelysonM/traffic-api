from src.trafficapi.domain.ports.repositories.accident_processing import (
    AccidentProcessingRepositoryInterface,
)
from src.trafficapi.adapters.repositories.sqlalchemy.shared import (
    DefaultAlchemyRepository,
)


class AccidentProcessingSqlAlchemyRepository(
    AccidentProcessingRepositoryInterface,
    DefaultAlchemyRepository,
):
    pass
