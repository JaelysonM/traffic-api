from sqlalchemy.orm import Session
from src.trafficapi.adapters.repositories.sqlalchemy.permissions import (
    PermissionSqlAlchemyRepository,
)
from src.trafficapi.domain.ports.unit_of_works.permissions import (
    PermissionUnitOfWorkInterface,
)
from src.trafficapi.adapters.unit_of_works.shared import (
    DefaultAlchemyUnitOfWork,
)


class PermissionSqlAlchemyUnitOfWork(
    DefaultAlchemyUnitOfWork, PermissionUnitOfWorkInterface
):
    def __enter__(self):
        self.session: Session = self.session_factory()
        self.permissions = PermissionSqlAlchemyRepository(
            self.session
        )
        return super().__enter__()
