from sqlalchemy import MetaData
from sqlalchemy.orm import registry
from src.trafficapi.adapters.db.models import (
    UsersTables,
    AccidentProcessingTables,
    TablesRegistration,
)
from src.trafficapi.config.containers import Container
from tests.fake_container import Container as FakeContainer

metadata = MetaData()
mapper_registry = registry(metadata=metadata)

users_tables = UsersTables(mapper_registry)
accident_processing_tables = AccidentProcessingTables(
    mapper_registry
)


def start_mappers(register=True, from_test=False):
    container = FakeContainer if from_test else Container
    TablesRegistration.inject_container(
        [users_tables, accident_processing_tables],
        container,
    )
    if register:
        users_tables.register()
        accident_processing_tables.register()
    else:
        users_tables.create()
        accident_processing_tables.create()


start_mappers(False)
