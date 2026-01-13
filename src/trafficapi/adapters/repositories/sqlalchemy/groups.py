from src.trafficapi.domain.ports.repositories.groups import (
    GroupRepositoryInterface,
)
from src.trafficapi.adapters.repositories.sqlalchemy.shared import (
    DefaultAlchemyRepository,
)


class GroupSqlAlchemyRepository(
    GroupRepositoryInterface, DefaultAlchemyRepository
):
    pass
