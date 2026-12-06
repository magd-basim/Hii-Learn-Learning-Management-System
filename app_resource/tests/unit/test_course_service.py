
import pytest

from app_resource.core.exceptions import (
    UserAlreadyExistsErrorMB,
)
from app_resource.models.course import CourseModelMB
from app_resource.models.role import RoleModelMB
from app_resource.models.user import UserModelMB
from app_resource.schemas.course import (
    CourseCreateSchemaMB,
    CourseInstructorAssignmentSchemaMB,
    CourseUpdateSchemaMB,
)
from app_resource.services.course_service import CourseServiceMB


@pytest.fixture
def course_serviceMB(db_session):

    return CourseServiceMB(db_session)


@pytest.fixture
def course_creatorMB(db_session):

    user = UserModelMB(
        username="coursecreator",
        email="coursecreator@example.com",
        hashed_password=None,
        first_name="Course",
        last_name="Creator",
        is_active=True,
        is_verified=True,
    )

    db_session.add(user)
    db_session.flush()

    return user


@pytest.fixture
def instructor_roleMB(db_session):

    role = RoleModelMB(
        name="Instructor",
        code="instructor",
        description="Course instructor role",
        scope_type="course",
        is_system=True,
        is_active=True,
    )

    db_session.add(role)
    db_session.flush()

    return role


@pytest.fixture
def course_create_dataMB():

    return CourseCreateSchemaMB(
        title="Python Backend Development",
        description=(
            "Learn Python backend development "
            "with practical FastAPI projects."
        ),
        short_description="Python backend course",
        level="beginner",
        language="en",
        price="0.00",
        is_free=True,
        visibility="public",
    )


def test_create_course_successfullyMB(
    course_serviceMB,
    course_creatorMB,
    course_create_dataMB,
    instructor_roleMB,
):

    course = course_serviceMB.create_courseMB(
        course_data=course_create_dataMB,
        created_by=course_creatorMB.id,
    )

    assert course.id is not None
    assert course.title == "Python Backend Development"
    assert course.slug == "python-backend-development"
    assert course.status == "draft"
    assert course.created_by == course_creatorMB.id


def test_generate_fallback_slug_for_arabic_titleMB(
    course_serviceMB,
):

    slug = course_serviceMB.generate_unique_slugMB(
        "تعلم البرمجة باللغة العربية"
    )

    assert slug == "course"


def test_generate_unique_slug_for_duplicate_titleMB(
    course_serviceMB,
    course_creatorMB,
    course_create_dataMB,
    instructor_roleMB,
):

    first_course = course_serviceMB.create_courseMB(
        course_data=course_create_dataMB,
        created_by=course_creatorMB.id,
    )

    second_course_data = CourseCreateSchemaMB(
        title="Python Backend Development",
        description=(
            "A second course about backend development "
            "using Python and FastAPI."
        ),
        price="0.00",
        is_free=True,
    )

    second_course = course_serviceMB.create_courseMB(
        course_data=second_course_data,
        created_by=course_creatorMB.id,
    )

    assert first_course.slug == "python-backend-development"
    assert second_course.slug == "python-backend-development-2"


def test_get_course_detailsMB(
    course_serviceMB,
    course_creatorMB,
    course_create_dataMB,
    instructor_roleMB,
):

    created_course = course_serviceMB.create_courseMB(
        course_data=course_create_dataMB,
        created_by=course_creatorMB.id,
    )

    course = course_serviceMB.get_courseMB(
        created_course.id
    )

    assert course.id == created_course.id


def test_update_course_title_and_slugMB(
    course_serviceMB,
    course_creatorMB,
    course_create_dataMB,
    instructor_roleMB,
):

    created_course = course_serviceMB.create_courseMB(
        course_data=course_create_dataMB,
        created_by=course_creatorMB.id,
    )

    update_data = CourseUpdateSchemaMB(
        title="Advanced FastAPI Development",
    )

    updated_course = course_serviceMB.update_courseMB(
        course_id=created_course.id,
        update_data=update_data,
    )

    assert updated_course.title == "Advanced FastAPI Development"
    assert updated_course.slug == "advanced-fastapi-development"


def test_get_courses_with_paginationMB(
    course_serviceMB,
    course_creatorMB,
    course_create_dataMB,
    instructor_roleMB,
):

    course_serviceMB.create_courseMB(
        course_data=course_create_dataMB,
        created_by=course_creatorMB.id,
    )

    result = course_serviceMB.get_coursesMB(
        page=1,
        page_size=10,
        created_by=course_creatorMB.id,
    )

    assert result["total"] == 1
    assert result["page"] == 1
    assert result["page_size"] == 10
    assert len(result["items"]) == 1


def test_archive_courseMB(
    course_serviceMB,
    course_creatorMB,
    course_create_dataMB,
    instructor_roleMB,
):

    course = course_serviceMB.create_courseMB(
        course_data=course_create_dataMB,
        created_by=course_creatorMB.id,
    )

    archived_course = course_serviceMB.archive_courseMB(
        course.id
    )

    assert archived_course.status == "archived"


def test_publishing_course_is_blocked_before_course_contentMB(
    course_serviceMB,
    course_creatorMB,
    course_create_dataMB,
    instructor_roleMB,
):

    course = course_serviceMB.create_courseMB(
        course_data=course_create_dataMB,
        created_by=course_creatorMB.id,
    )

    with pytest.raises(ValueError):

        course_serviceMB.update_course_statusMB(
            course_id=course.id,
            new_status="published",
        )


def test_assign_instructor_to_courseMB(
    course_serviceMB,
    course_creatorMB,
    course_create_dataMB,
    instructor_roleMB,
    db_session,
):

    target_user = UserModelMB(
        username="targetinstructor",
        email="targetinstructor@example.com",
        hashed_password=None,
        first_name="Target",
        last_name="Instructor",
        is_active=True,
        is_verified=True,
    )

    db_session.add(target_user)
    db_session.flush()

    course = course_serviceMB.create_courseMB(
        course_data=course_create_dataMB,
        created_by=course_creatorMB.id,
    )

    assignment = course_serviceMB.assign_instructorMB(
        course_id=course.id,
        assignment_data=CourseInstructorAssignmentSchemaMB(
            user_id=target_user.id,
            role_code="instructor",
        ),
        assigned_by_user_id=course_creatorMB.id,
    )

    assert assignment.user_id == target_user.id
    assert assignment.scope_type == "course"
    assert assignment.scope_id == course.id


def test_assign_same_instructor_twiceMB(
    course_serviceMB,
    course_creatorMB,
    course_create_dataMB,
    instructor_roleMB,
    db_session,
):

    target_user = UserModelMB(
        username="duplicateinstructor",
        email="duplicateinstructor@example.com",
        hashed_password=None,
        first_name="Duplicate",
        last_name="Instructor",
        is_active=True,
        is_verified=True,
    )

    db_session.add(target_user)
    db_session.flush()

    course = course_serviceMB.create_courseMB(
        course_data=course_create_dataMB,
        created_by=course_creatorMB.id,
    )

    assignment_data = CourseInstructorAssignmentSchemaMB(
        user_id=target_user.id,
        role_code="instructor",
    )

    course_serviceMB.assign_instructorMB(
        course_id=course.id,
        assignment_data=assignment_data,
        assigned_by_user_id=course_creatorMB.id,
    )

    with pytest.raises(UserAlreadyExistsErrorMB):

        course_serviceMB.assign_instructorMB(
            course_id=course.id,
            assignment_data=assignment_data,
            assigned_by_user_id=course_creatorMB.id,
        )
