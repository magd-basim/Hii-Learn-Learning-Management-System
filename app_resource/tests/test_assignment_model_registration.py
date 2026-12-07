
import app_resource.models

from app_resource.database.base import Base


def test_assignment_table_is_registeredMB():

    assert "assignments" in Base.metadata.tables


def test_assignment_required_columns_are_registeredMB():

    assignment_table = Base.metadata.tables["assignments"]

    required_columns = {
        "id",
        "course_id",
        "lesson_id",
        "created_by",
        "title",
        "description",
        "instructions",
        "max_score",
        "due_date",
        "allow_late_submission",
        "allow_resubmission",
        "max_attempts",
        "status",
        "created_at",
        "updated_at",
    }

    assert required_columns.issubset(
        set(assignment_table.columns.keys())
    )


def test_assignment_foreign_keys_are_registeredMB():

    assignment_table = Base.metadata.tables["assignments"]

    foreign_key_targets = {
        foreign_key.target_fullname
        for column in assignment_table.columns
        for foreign_key in column.foreign_keys
    }

    assert "courses.id" in foreign_key_targets
    assert "lessons.id" in foreign_key_targets
    assert "users.id" in foreign_key_targets


def test_assignment_database_constraints_are_registeredMB():

    assignment_table = Base.metadata.tables["assignments"]

    constraint_names = {
        constraint.name
        for constraint in assignment_table.constraints
    }

    assert "ck_assignments_max_score_positive" in constraint_names
    assert "ck_assignments_max_attempts_positive" in constraint_names
    assert "ck_assignments_status" in constraint_names
