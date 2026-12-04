from sqlalchemy import text

def test_database_connection(db_session):

    result = db_session.execute(
        text("SELECT 1")
    ).scalar_one()

    assert result == 1


def test_database_session(db_session):

    assert db_session.is_active is True

    result = db_session.execute(
        text("SELECT 1")
    ).scalar_one()

    assert result == 1