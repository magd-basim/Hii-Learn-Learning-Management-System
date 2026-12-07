
from app_resource.main import app


def test_assignment_routes_are_registeredMB():

    paths = app.openapi()["paths"]

    expected_routes = {
        "/api/v1/courses/{course_id}/assignments": {
            "get",
            "post",
        },
        "/api/v1/assignments/{assignment_id}": {
            "get",
            "put",
            "delete",
        },
        "/api/v1/assignments/{assignment_id}/publish": {
            "post",
        },
        "/api/v1/assignments/{assignment_id}/close": {
            "post",
        },
        
        "/api/v1/lessons/{lesson_id}/access": {
            "post",
        },
        "/api/v1/lessons/{lesson_id}/complete": {
            "post",
        },
        "/api/v1/lessons/{lesson_id}/incomplete": {
            "post",
        },
        "/api/v1/courses/{course_id}/progress/me": {
            "get",
        },
        "/api/v1/users/me/learning-overview": {
            "get",
        },
        "/api/v1/courses/{course_id}/students/progress": {
            "get",
        },
    }

    for path, expected_methods in expected_routes.items():

        assert path in paths

        assert expected_methods.issubset(
            set(paths[path].keys())
        )


def test_submission_routes_are_registeredMB():

    paths = app.openapi()["paths"]

    expected_routes = {
        "/api/v1/assignments/{assignment_id}/submissions": {
            "get",
            "post",
        },
        "/api/v1/assignments/{assignment_id}/submissions/me": {
            "get",
        },
        "/api/v1/submissions/{submission_id}": {
            "get",
            "put",
        },
        "/api/v1/submissions/{submission_id}/attempts": {
            "get",
        },
        "/api/v1/submissions/{submission_id}/files/{file_id}/download": {
            "get",
        },
    }

    for path, expected_methods in expected_routes.items():

        assert path in paths

        assert expected_methods.issubset(
            set(paths[path].keys())
        )


def test_grading_routes_are_registeredMB():

    paths = app.openapi()["paths"]

    expected_routes = {
        "/api/v1/submissions/{submission_id}/grade": {
            "get",
            "post",
        },
        "/api/v1/grades/{grade_id}": {
            "put",
        },
        "/api/v1/courses/{course_id}/grades/me": {
            "get",
        },
        "/api/v1/courses/{course_id}/grading-overview": {
            "get",
        },
    }

    for path, expected_methods in expected_routes.items():

        assert path in paths

        assert expected_methods.issubset(
            set(paths[path].keys())
        )


def test_lms_schemas_are_exposedMB():

    schemas = app.openapi()["components"]["schemas"]

    expected_schemas = {
        "AssignmentCreateSchemaMB",
        "AssignmentUpdateSchemaMB",
        "AssignmentResponseSchemaMB",
        "SubmissionCreateSchemaMB",
        "SubmissionUpdateSchemaMB",
        "SubmissionResponseSchemaMB",
        "SubmissionFileResponseSchemaMB",
        "GradeCreateSchemaMB",
        "GradeUpdateSchemaMB",
        "GradeResponseSchemaMB",
        "StudentGradeSummarySchemaMB",        
        "LessonProgressResponseSchemaMB",
        "CourseProgressResponseSchemaMB",
        "LessonCompletionSchemaMB",
        "StudentProgressSummarySchemaMB",

    }

    assert expected_schemas.issubset(
        set(schemas.keys())
    )
