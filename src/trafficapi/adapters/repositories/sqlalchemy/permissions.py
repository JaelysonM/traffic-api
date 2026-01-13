from src.trafficapi.domain.entities import (
    PermissionEntity,
)
from src.trafficapi.domain.ports.repositories.permissions import (
    PermissionRepositoryInterface,
)
from src.trafficapi.adapters.repositories.sqlalchemy.shared import (
    DefaultAlchemyRepository,
)


class PermissionSqlAlchemyRepository(
    PermissionRepositoryInterface, DefaultAlchemyRepository
):
    def _delete(self, permission):  # pragma: no cover
        raise Exception("Permission deletion not allowed")

    def _find_by_code(self, code: str) -> PermissionEntity:
        return (
            self.session.query(PermissionEntity)
            .filter_by(code=code)
            .first()
        )
