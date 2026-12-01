from sqlalchemy import text
from app_resource.database.database import (engine,SessionLocal,test_database_connectionMB,get_db_sessionMB)


def test_database_connection():

    assert test_database_connectionMB() is True


def test_database_engine():

    assert engine is not None


def test_database_session():

    db = SessionLocal()

    try:
        result = db.execute(
            text("SELECT 1")
        ).scalar_one()

        assert result == 1

    finally:
        db.close()



def test_get_db_session_dependency():

    db_generator = get_db_sessionMB()

    db = next(db_generator)

    assert db.is_active is True

    result = db.execute(
        text("SELECT 1")
    ).scalar_one()

    assert result == 1

    db_generator.close()

    assert db.is_active is False