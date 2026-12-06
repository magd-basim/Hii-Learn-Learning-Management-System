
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
            UserModelMB.email == email
        ).first()

        if user is None:
            raise ValueError(
                f"User with email {email} was not found"
            )

        user.is_verified = True

        db_session.flush()

        return user

    return mark_verifiedMB


@pytest.fixture()
def client(db_session):

    previous_audit_session_factory = getattr(
        app.state,
        "audit_session_factory",
        None,
    )

    had_previous_audit_session_factory = hasattr(
        app.state,
        "audit_session_factory",
    )

    previous_db_override = app.dependency_overrides.get(
        get_db_sessionMB
    )

    def override_get_db_sessionMB():

        yield db_session

    app.dependency_overrides[
        get_db_sessionMB
    ] = override_get_db_sessionMB

    app.state.audit_session_factory = (
        lambda: TestingSessionLocal(
            bind=db_session.get_bind()
        )
    )

    try:

        with TestClient(app) as test_client:
            yield test_client

    finally:

        if previous_db_override is None:
            app.dependency_overrides.pop(
                get_db_sessionMB,
                None,
            )
        else:
            app.dependency_overrides[
                get_db_sessionMB
            ] = previous_db_override

        if had_previous_audit_session_factory:
            app.state.audit_session_factory = (
                previous_audit_session_factory
            )
        else:
            delattr(
                app.state,
                "audit_session_factory",
            )


@pytest.fixture
def disable_real_email_delivery(monkeypatch):

    def fake_send_emailMB(
        self,
        *args,
        **kwargs,
    ):
        return True

    monkeypatch.setattr(
        EmailServiceMB,
        "send_emailMB",
        fake_send_emailMB,
    )
