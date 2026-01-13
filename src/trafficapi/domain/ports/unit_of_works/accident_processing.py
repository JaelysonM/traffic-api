from src.trafficapi.domain.ports.repositories.accident_processing import (
    AccidentProcessingRepositoryInterface,
)
from src.trafficapi.domain.ports.unit_of_works import (
    DefaultUnitOfWorkInterface,
)


class AccidentProcessingUnitOfWorkInterface(
    DefaultUnitOfWorkInterface
):
    accident_processing: AccidentProcessingRepositoryInterface

    def __enter__(
        self,
    ) -> "AccidentProcessingUnitOfWorkInterface":
        return self
