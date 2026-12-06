
from types import SimpleNamespace
from unittest.mock import MagicMock

from app_resource.services.resource_access_service import (
    ResourceAccessServiceMB,
)


def create_submission_access_serviceMB():

    service = ResourceAccessServiceMB(
        db=MagicMock(),
    )

    service.authorization_service = MagicMock()

    return service


def create_submissionMB(
    student_id=10,
    course_id=100,
):

    return SimpleNamespace(
        student_id=student_id,
        course_id=course_id,
        status="submitted",
    )


def test_submission_owner_is_detected_using_student_idMB():

    service = create_submission_access_serviceMB()

    submission = create_submissionMB(
        student_id=10,
    )

    owner_id = service.get_resource_owner_idMB(
        submission
    )

    assert owner_id == 10


def test_student_can_read_own_submissionMB():

    service = create_submission_access_serviceMB()

    service.authorization_service.check_user_scope_accessMB.return_value = True

    service.authorization_service.check_user_permissionMB.return_value = True

    submission = create_submissionMB(
        student_id=10,
    )

    result = service.check_user_submission_accessMB(
        current_user_id=10,
        submission=submission,
        action="read",
    )

    assert result is True

    service.authorization_service.check_user_permissionMB.assert_called_once_with(
        user_id=10,
        permission_code="submission.read",
        scope_type="course",
        scope_id=100,
    )


def test_student_cannot_read_another_student_submissionMB():

    service = create_submission_access_serviceMB()

    service.authorization_service.check_user_scope_accessMB.return_value = True

    service.authorization_service.check_user_roleMB.return_value = False

    service.authorization_service.check_user_permissionMB.return_value = True

    submission = create_submissionMB(
        student_id=10,
        course_id=100,
    )

    result = service.check_user_submission_accessMB(
        current_user_id=20,
        submission=submission,
        action="read",
    )

    assert result is False

    service.authorization_service.check_user_permissionMB.assert_not_called()


def test_instructor_can_read_submission_in_managed_courseMB():

    service = create_submission_access_serviceMB()

    service.authorization_service.check_user_roleMB.side_effect = (
        lambda **kwargs: kwargs["role_code"] == "instructor"
    )

    service.authorization_service.check_user_permissionMB.return_value = True

    submission = create_submissionMB(
        student_id=10,
        course_id=100,
    )

    result = service.check_user_submission_accessMB(
        current_user_id=30,
        submission=submission,
        action="read",
    )

    assert result is True

    service.authorization_service.check_user_permissionMB.assert_called_once_with(
        user_id=30,
        permission_code="submission.read",
        scope_type="course",
        scope_id=100,
    )


def test_instructor_can_grade_submission_in_managed_courseMB():

    service = create_submission_access_serviceMB()

    service.authorization_service.check_user_roleMB.side_effect = (
        lambda **kwargs: kwargs["role_code"] == "instructor"
    )

    service.authorization_service.check_user_permissionMB.return_value = True

    submission = create_submissionMB(
        student_id=10,
        course_id=100,
    )

    result = service.check_user_submission_accessMB(
        current_user_id=30,
        submission=submission,
        action="grade",
    )

    assert result is True

    service.authorization_service.check_user_permissionMB.assert_called_once_with(
        user_id=30,
        permission_code="submission.grade",
        scope_type="course",
        scope_id=100,
    )


def test_student_cannot_grade_own_submissionMB():

    service = create_submission_access_serviceMB()

    submission = create_submissionMB(
        student_id=10,
    )

    result = service.check_user_submission_accessMB(
        current_user_id=10,
        submission=submission,
        action="grade",
    )

    assert result is False

    service.authorization_service.check_user_permissionMB.assert_not_called()


def test_instructor_cannot_access_submission_from_another_courseMB():

    service = create_submission_access_serviceMB()

    service.authorization_service.check_user_roleMB.return_value = False

    submission = create_submissionMB(
        student_id=10,
        course_id=200,
    )

    result = service.check_user_submission_accessMB(
        current_user_id=30,
        submission=submission,
        action="read",
    )

    assert result is False

    service.authorization_service.check_user_permissionMB.assert_not_called()


def test_submission_update_requires_owner_permissionMB():

    service = create_submission_access_serviceMB()

    service.authorization_service.check_user_scope_accessMB.return_value = True

    service.authorization_service.check_user_permissionMB.return_value = True

    submission = create_submissionMB(
        student_id=10,
    )

    result = service.check_user_submission_accessMB(
        current_user_id=10,
        submission=submission,
        action="update",
    )

    assert result is True

    service.authorization_service.check_user_permissionMB.assert_called_once_with(
        user_id=10,
        permission_code="submission.update",
        scope_type="course",
        scope_id=100,
    )
