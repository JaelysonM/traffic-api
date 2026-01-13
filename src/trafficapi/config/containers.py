from dependency_injector import containers, providers
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from src.trafficapi import config
from src.trafficapi.adapters.unit_of_works import (
    UserSqlAlchemyUnitOfWork,
    GroupSqlAlchemyUnitOfWork,
    TokenSqlAlchemyUnitOfWork,
    PermissionSqlAlchemyUnitOfWork,
)
from src.trafficapi.adapters.unit_of_works.accident_processing import (
    AccidentProcessingSqlAlchemyUnitOfWork,
)
from src.trafficapi.adapters.use_cases import (
    UserService,
    GroupService,
    PermissionService,
    TokenService,
)
from src.trafficapi.adapters.use_cases.accident_processing import (
    AccidentProcessingService,
)
from src.trafficapi.config.settings import settings

from src.trafficapi.adapters.services.notification.email import (
    EmailNotificationService,
)


from src.trafficapi.adapters.services.pdf.jinja import (
    JinjaPDFGenerator,
)

from src.trafficapi.adapters.services.storage import (
    S3StorageService,
    MinIOStorageService,
)

from src.trafficapi.adapters.services.predictor import (
    AccidentPredictorService,
)

from src.trafficapi.adapters.services.rate_limiting import (
    MemoryRateLimiter,
    RedisRateLimiter,
)

ENGINE = create_engine(config.get_database_uri())


class Container(containers.DeclarativeContainer):
    wiring_config = containers.WiringConfiguration(
        packages=[
            "..adapters.entrypoints.api.v1",
        ]
    )

    def DEFAULT_SESSION_FACTORY():
        return scoped_session(
            sessionmaker(
                bind=ENGINE, expire_on_commit=False
            )
        )

    user_uow = providers.Factory(
        UserSqlAlchemyUnitOfWork,
        session_factory=DEFAULT_SESSION_FACTORY,
    )

    group_uow = providers.Factory(
        GroupSqlAlchemyUnitOfWork,
        session_factory=DEFAULT_SESSION_FACTORY,
    )

    permission_uow = providers.Factory(
        PermissionSqlAlchemyUnitOfWork,
        session_factory=DEFAULT_SESSION_FACTORY,
    )

    token_uow = providers.Factory(
        TokenSqlAlchemyUnitOfWork,
        session_factory=DEFAULT_SESSION_FACTORY,
    )

    accident_processing_uow = providers.Factory(
        AccidentProcessingSqlAlchemyUnitOfWork,
        session_factory=DEFAULT_SESSION_FACTORY,
    )

    notification_service = providers.Factory(
        EmailNotificationService,
    )

    pdf_service = providers.Factory(
        JinjaPDFGenerator,
    )

    storage_service = providers.Singleton(
        S3StorageService
        if settings.STORAGE_PROVIDER == "s3"
        else MinIOStorageService,
    )

    token_service = providers.Factory(
        TokenService,
        uow=token_uow,
    )

    group_service = providers.Factory(
        GroupService,
        uow=group_uow,
        permission_uow=permission_uow,
    )

    permission_service = providers.Factory(
        PermissionService, uow=permission_uow
    )

    # Rate Limiter Configuration
    rate_limiter = (
        providers.Singleton(
            RedisRateLimiter,
            redis_url=settings.REDIS_URL,
            password=settings.REDIS_PASSWORD,
            db=settings.REDIS_DB,
        )
        if settings.RATE_LIMITING_BACKEND == "redis"
        else providers.Singleton(MemoryRateLimiter)
    )

    user_service = providers.Factory(
        UserService,
        uow=user_uow,
        group_uow=group_uow,
        token_service=token_service,
        notification_service=notification_service,
    )

    predictor_service = providers.Singleton(
        AccidentPredictorService,
    )

    accident_processing_service = providers.Factory(
        AccidentProcessingService,
        uow=accident_processing_uow,
        storage_service=storage_service,
        predictor_service=predictor_service,
    )
