from sqlalchemy.orm import Session
from src.trafficapi.adapters.repositories.sqlalchemy.accident_processing import (
    AccidentProcessingSqlAlchemyRepository,
)
from src.trafficapi.domain.ports.unit_of_works.accident_processing import (
    AccidentProcessingUnitOfWorkInterface,
)
from src.trafficapi.adapters.unit_of_works.shared import (
    DefaultAlchemyUnitOfWork,
)


class AccidentProcessingSqlAlchemyUnitOfWork(
    DefaultAlchemyUnitOfWork,
    AccidentProcessingUnitOfWorkInterface,
):
    def __enter__(self):
        self.session: Session = self.session_factory()
        self.accident_processing = (
            AccidentProcessingSqlAlchemyRepository(
                self.session
            )
        )
        return super().__enter__()
