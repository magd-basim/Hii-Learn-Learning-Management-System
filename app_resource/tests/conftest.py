import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app_resource.core.config import settings
from app_resource.database.base import Base
from app_resource.database.database import get_db_sessionMB
from app_resource.main import app
from app_resource.services.email_service import EmailServiceMB

import app_resource.models

from app_resource.models.user import UserModelMB


test_engine = create_engine(
    settings.TEST_DATABASE_URL,
    pool_pre_ping=True,
)


if settings.TEST_DATABASE_URL == settings.DATABASE_URL:
    raise RuntimeError(
        "Test database must be different from development database"
    )


TestingSessionLocal = sessionmaker(
    bind=test_engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
    join_transaction_mode="create_savepoint",
)


@pytest.fixture(scope="session", autouse=True)
def prepare_test_databaseMB():

    Base.metadata.create_all(
        bind=test_engine
    )

    yield

    Base.metadata.drop_all(
        bind=test_engine
    )


@pytest.fixture()
def db_session():

    connection = test_engine.connect()
    transaction = connection.begin()

    db = TestingSessionLocal(
        bind=connection
    )

    try:
        yield db

    finally:
        db.close()

        if transaction.is_active:
            transaction.rollback()

        connection.close()


@pytest.fixture
def mark_user_verifiedMB(db_session):

    def mark_verifiedMB(email: str):

        user = db_session.query(UserModelMB).filter(
            UserModelMB.email