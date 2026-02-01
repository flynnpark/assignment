from collections.abc import AsyncGenerator

from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import Settings, get_settings
from app.repositories.patient import PatientRepository, SQLAlchemyPatientRepository
from app.repositories.vital import SQLAlchemyVitalRepository, VitalRepository
from app.services.inference import InferenceService
from app.services.patient import PatientService
from app.services.vital import VitalService


class AppProvider(Provider):
    @provide(scope=Scope.APP)
    def get_settings(self) -> Settings:
        return get_settings()

    @provide(scope=Scope.APP)
    def get_engine(self, settings: Settings) -> AsyncEngine:
        return create_async_engine(settings.database_url, echo=False)

    @provide(scope=Scope.APP)
    def get_sessionmaker(self, engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
        return async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    @provide(scope=Scope.REQUEST)
    async def get_db(self, sessionmaker: async_sessionmaker[AsyncSession]) -> AsyncGenerator[AsyncSession]:
        async with sessionmaker() as session:
            yield session

    @provide(scope=Scope.REQUEST)
    def get_patient_repository(self, session: AsyncSession) -> PatientRepository:
        return SQLAlchemyPatientRepository(session)

    @provide(scope=Scope.REQUEST)
    def get_vital_repository(self, session: AsyncSession) -> VitalRepository:
        return SQLAlchemyVitalRepository(session)

    @provide(scope=Scope.REQUEST)
    def get_patient_service(self, repository: PatientRepository, session: AsyncSession) -> PatientService:
        return PatientService(repository, session)

    @provide(scope=Scope.REQUEST)
    def get_vital_service(
        self,
        vital_repository: VitalRepository,
        patient_repository: PatientRepository,
        session: AsyncSession,
    ) -> VitalService:
        return VitalService(vital_repository, patient_repository, session)

    @provide(scope=Scope.REQUEST)
    def get_inference_service(
        self,
        vital_repository: VitalRepository,
        patient_repository: PatientRepository,
        settings: Settings,
    ) -> InferenceService:
        return InferenceService(vital_repository, patient_repository, settings)
