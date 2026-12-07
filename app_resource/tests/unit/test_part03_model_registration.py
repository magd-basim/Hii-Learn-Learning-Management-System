from sqlalchemy.orm import configure_mappers

import app_resource.models

from app_resource.database.base import Base

EXPECTED_PART03_TABLES = {
    "courses",
    "course_sections",
    "lessons",
    "lesson_materials",
    "stored_files",
    "enrollments",
    "assignments",
    "submissions",
    "submission_files",
    "grades",
    "lesson_progress",
    "certificates",
    "announcements",
    "discussion_threads",
    "discussion_replies",
    "notifications",
}

def test_part03_models_are_registeredMB():

    registered_tables = set(
        Base.metadata.tables.keys()
    )

    missing_tables = (
        EXPECTED_PART03_TABLES - registered_tables
    )

    assert not missing_tables, (
        f"Models are not registered: {sorted(missing_tables)}"
    )

def test_part03_foreign_keys_are_registeredMB():

    expected_foreign_keys = {
        "assignments": {
            "courses.id",
            "lessons.id",
            "users.id",
        },
        "submissions": {
            "assignments.id",
            "users.id",
        },
        "submission_files": {
            "submissions.id",
            "stored_files.id",
        },
        "grades": {
            "submissions.id",
            "users.id",
        },
        "lesson_progress": {
            "users.id",
            "lessons.id",
            "courses.id",
        },
        "certificates": {
            "users.id",
            "courses.id",
            "enrollments.id",
        },
        "notifications": {
            "users.id",
        },
    }

    for table_name, expected_targets in expected_foreign_keys.items():

        table = Base.metadata.tables[table_name]

        actual_targets = {
            foreign_key.target_fullname
            for foreign_key in table.foreign_keys
        }

        missing_targets = expected_targets - actual_targets

        assert not missing_targets, (
            f"{table_name} is missing foreign keys: "
            f"{sorted(missing_targets)}"
        )

def test_part03_unique_constraints_are_registeredMB():

    expected_constraints = {
        "submissions": {
            (
                "assignment_id",
                "student_id",
                "attempt_number",
            ),
        },
        "submission_files": {
            (
                "submission_id",
                "file_id",
            ),
        },
        "grades": {
            ("submission_id",),
        },
        "lesson_progress": {
            (
                "student_id",
                "lesson_id",
            ),
        },
        "certificates": {
            ("certificate_number",),
            ("verification_code",),
            (
                "student_id",
                "course_id",
            ),
        },
        "notifications": {
            (
                "user_id",
                "event_key",
            ),
        },
    }

    for table_name, expected_sets in expected_constraints.items():

        table = Base.metadata.tables[table_name]

        actual_sets = {
            tuple(column.name for column in constraint.columns)
            for constraint in table.constraints
            if constraint.__class__.__name__ == "UniqueConstraint"
        }

        missing_sets = expected_sets - actual_sets

        assert not missing_sets, (
            f"{table_name} is missing unique constraints: "
            f"{sorted(missing_sets)}"
        )

def test_sqlalchemy_relationship_mappings_are_validMB():

    configure_mappers()

    assert set(Base.metadata.tables.keys()).issuperset(
        EXPECTED_PART03_TABLES
    )