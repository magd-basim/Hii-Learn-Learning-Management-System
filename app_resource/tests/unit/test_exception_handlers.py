
import asyncio

import pytest

from app_resource.api.exception_handlers import (
    business_error_handlerMB,
)
from app_resource.core.exceptions import (
    AlreadyEnrolledErrorMB,
    CourseNotFoundErrorMB,
    DiscussionClosedErrorMB,
    FileAccessDeniedErrorMB,
    FileSizeLimitExceededErrorMB,
    InvalidCourseStatusErrorMB,
    InvalidFileTypeErrorMB,
    NotificationNotFoundErrorMB,
)


@pytest.mark.parametrize(
    "exception_instance, expected_status",
    [
        (
            CourseNotFoundErrorMB("Course not found"),
            404,
        ),
        (
            NotificationNotFoundErrorMB("Notification not found"),
            404,
        ),
        (
            AlreadyEnrolledErrorMB("Student already enrolled"),
            409,
        ),
        (
            DiscussionClosedErrorMB("Discussion is closed"),
            409,
        ),
        (
            FileAccessDeniedErrorMB("File access denied"),
            403,
        ),
        (
            FileSizeLimitExceededErrorMB("File is too large"),
            413,
        ),
        (
            InvalidFileTypeErrorMB("Unsupported file type"),
            415,
        ),
        (
            InvalidCourseStatusErrorMB("Invalid course status"),
            400,
        ),
    ],
)
def test_business_exception_http_statusMB(
    exception_instance,
    expected_status,
):

    response = asyncio.run(
        business_error_handlerMB(
            request=None,
            exc=exception_instance,
        )
    )

    assert response.status_code == expected_status


def test_business_exception_response_does_not_expose_tracebackMB():

    response = asyncio.run(
        business_error_handlerMB(
            request=None,
            exc=CourseNotFoundErrorMB(
                "Course not found"
            ),
        )
    )

    response_body = response.body.decode("utf-8")

    assert "Traceback" not in response_body
    assert "sqlalchemy" not in response_body.lower()
    assert "SELECT " not in response_body
