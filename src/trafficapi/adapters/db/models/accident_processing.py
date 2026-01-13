from sqlalchemy import (
    BigInteger,
    Column,
    DateTime,
    Float,
    ForeignKey,
    String,
    Table,
    func,
)
from sqlalchemy.orm import relationship
from src.trafficapi.adapters.db.models.base import (
    TablesRegistration,
)
from src.trafficapi.domain.entities.accident_processing_entity import (
    AccidentProcessingEntity,
)


class AccidentProcessingTables(TablesRegistration):
    def __init__(self, mapper_registry):
        self.mapper_registry = mapper_registry

    def create(self):
        self.accident_processing = Table(
            "accident_processings",
            self.mapper_registry.metadata,
            Column(
                "id",
                BigInteger,
                primary_key=True,
                autoincrement=True,
            ),
            Column(
                "image_path",
                String(500),
                nullable=False,
            ),
            Column(
                "result",
                String(50),
                nullable=False,
            ),
            Column(
                "confidence",
                Float,
                nullable=False,
            ),
            Column(
                "user_id",
                BigInteger,
                ForeignKey("users.id"),
                nullable=False,
            ),
            Column(
                "created_at",
                DateTime,
                server_default=func.now(),
                nullable=False,
            ),
        )

    def register(self):
        self.mapper_registry.map_imperatively(
            AccidentProcessingEntity,
            self.accident_processing,
            properties={
                "user": relationship(
                    "UserEntity",
                    lazy="joined",
                    viewonly=True,
                )
            },
        )
        super().register()
