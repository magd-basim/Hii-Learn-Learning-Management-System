
from sqlalchemy.orm import configure_mappers

import app_resource.models

from app_resource.database.base import Base


def test_part03_models_are_registeredMB():

    expected_tables = {
        "courses",
        "course_sections",
        "lessons",
        "lesson_materials",
        "stored_files",
        "enrollments",
        "announcements",
        "discussion_threads",
        "discussion_replies",
        "notifications",
    }

    registered_tables = set(
        Base.metadata.tables.keys()
    )

    missing_tables = expected_tables - registered_tables

    assert not missing_tables, (
        f"Models are not registered: {sorted(missing_tables)}"
    )


def test_communication_foreign_keys_are_registeredMB():

    announcement_table = Base.metadata.tables[
        "announcements"
    ]

    thread_table = Base.metadata.tables[
        "discussion_threads"
    ]

    reply_table = Base.metadata.tables[
        "discussion_replies"
    ]

    notification_table = Base.metadata.tables[
        "notifications"
    ]

    assert any(
        foreign_key.target_fullname == "courses.id"
        for foreign_key in announcement_table.foreign_keys
    )

    assert any(
        foreign_key.target_fullname == "courses.id"
        for foreign_key in thread_table.foreign_keys
    )

    assert any(
        foreign_key.target_fullname == "lessons.id"
        for foreign_key in thread_table.foreign_keys
    )

    assert any(
        foreign_key.target_fullname == "discussion_threads.id"
        for foreign_key in reply_table.foreign_keys
    )

    assert any(
        foreign_key.target_fullname == "discussion_replies.id"
        for foreign_key in reply_table.foreign_keys
    )

    assert any(
        foreign_key.target_fullname == "users.id"
        for foreign_key in notification_table.foreign_keys
    )


def test_notification_event_key_unique_constraintMB():

    notification_table = Base.metadata.tables[
        "notifications"
    ]

    unique_columns = {
        tuple(column.name for column in constraint.columns)
        for constraint in notification_table.constraints
        if constraint.__class__.__name__ == "UniqueConstraint"
    }

    assert ("user_id", "event_key") in unique_columns


def test_sqlalchemy_relationship_mappings_are_validMB():

    configure_mappers()

    assert "discussion_threads" in Base.metadata.tables
    assert "discussion_replies" in Base.metadata.tables
