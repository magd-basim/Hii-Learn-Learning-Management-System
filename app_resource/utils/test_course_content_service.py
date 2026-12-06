
import pytest

from app_resource.models.course import CourseModelMB
from app_resource.models.course_content import (
    CourseSectionModelMB,
    LessonModelMB,
)
from app_resource.models.user import UserModelMB
from app_resource.schemas.course_content import (
    ContentReorderSchemaMB,
    CourseSectionCreateSchemaMB,
    CourseSectionUpdateSchemaMB,
    LessonCreateSchemaMB,
    LessonMaterialCreateSchemaMB,
)
from app_resource.services.course_content_service import (
    CourseContentBaseServiceMB,
    CourseSectionServiceMB,
    LessonMaterialServiceMB,
    LessonServiceMB,
)


@pytest.fixture
def content_userMB(db_session):

    user = UserModelMB(
        username="contentmanager",
        email="contentmanager@example.com",
        hashed_password=None,
        first_name="Content",
        last_name="Manager",
        is_active=True,
        is_verified=True,
    )

    db_session.add(user)
    db_session.flush()

    return user


@pytest.fixture
def content_courseMB(db_session, content_userMB):

    course = CourseModelMB(
        title="Python Content Course",
        slug="python-content-course",
        description="A course used for content management tests.",
        level="beginner",
        language="en",
        price=0,
        is_free=True,
        status="draft",
        visibility="public",
        created_by=content_userMB.id,
    )

    db_session.add(course)
    db_session.flush()

    return course


@pytest.fixture
def allow_course_content_permissionsMB(monkeypatch):

    monkeypatch.setattr(
        CourseContentBaseServiceMB,
        "require_course_permissionMB",
        lambda self, user_id, course_id, permission_code: None,
    )

    monkeypatch.setattr(
        CourseContentBaseServiceMB,
        "check_course_permissionMB",
        lambda self, user_id, course_id, permission_code: True,
    )

    monkeypatch.setattr(
        CourseContentBaseServiceMB,
        "user_has_course_student_roleMB",
        lambda self, user_id, course_id: False,
    )


def test_create_course_sectionMB(
    db_session,
    content_courseMB,
    content_userMB,
    allow_course_content_permissionsMB,
):

    service = CourseSectionServiceMB(db_session)

    section = service.create_course_sectionMB(
        course_id=content_courseMB.id,
        section_data=CourseSectionCreateSchemaMB(
            title="Introduction",
            description="Course introduction section",
        ),
        user_id=content_userMB.id,
    )

    assert section.id is not None
    assert section.course_id == content_courseMB.id
    assert section.title == "Introduction"
    assert section.position == 1
    assert section.is_published is False


def test_section_positions_are_incrementedMB(
    db_session,
    content_courseMB,
    content_userMB,
    allow_course_content_permissionsMB,
):

    service = CourseSectionServiceMB(db_session)

    first_section = service.create_course_sectionMB(
        content_courseMB.id,
        CourseSectionCreateSchemaMB(title="First Section"),
        content_userMB.id,
    )

    second_section = service.create_course_sectionMB(
        content_courseMB.id,
        CourseSectionCreateSchemaMB(title="Second Section"),
        content_userMB.id,
    )

    assert first_section.position == 1
    assert second_section.position == 2


def test_get_course_sections_in_position_orderMB(
    db_session,
    content_courseMB,
    content_userMB,
    allow_course_content_permissionsMB,
):

    service = CourseSectionServiceMB(db_session)

    service.create_course_sectionMB(
        content_courseMB.id,
        CourseSectionCreateSchemaMB(title="First Section"),
        content_userMB.id,
    )

    service.create_course_sectionMB(
        content_courseMB.id,
        CourseSectionCreateSchemaMB(title="Second Section"),
        content_userMB.id,
    )

    sections = service.get_course_sectionsMB(
        content_courseMB.id,
        content_userMB.id,
    )

    assert [section.position for section in sections] == [1, 2]


def test_update_course_sectionMB(
    db_session,
    content_courseMB,
    content_userMB,
    allow_course_content_permissionsMB,
):

    section_service = CourseSectionServiceMB(db_session)

    section = section_service.create_course_sectionMB(
        content_courseMB.id,
        CourseSectionCreateSchemaMB(title="Old Section Title"),
        content_userMB.id,
    )

    updated_section = section_service.update_course_sectionMB(
        section.id,
        CourseSectionUpdateSchemaMB(
            title="Updated Section Title",
            description="Updated description",
        ),
        content_userMB.id,
    )

    assert updated_section.title == "Updated Section Title"
    assert updated_section.description == "Updated description"


def test_reorder_course_sectionsMB(
    db_session,
    content_courseMB,
    content_userMB,
    allow_course_content_permissionsMB,
):

    service = CourseSectionServiceMB(db_session)

    first_section = service.create_course_sectionMB(
        content_courseMB.id,
        CourseSectionCreateSchemaMB(title="First Section"),
        content_userMB.id,
    )

    second_section = service.create_course_sectionMB(
        content_courseMB.id,
        CourseSectionCreateSchemaMB(title="Second Section"),
        content_userMB.id,
    )

    reordered_sections = service.reorder_course_sectionsMB(
        content_courseMB.id,
        ContentReorderSchemaMB(
            item_ids=[
                second_section.id,
                first_section.id,
            ]
        ),
        content_userMB.id,
    )

    assert reordered_sections[0].id == second_section.id
    assert reordered_sections[0].position == 1
    assert reordered_sections[1].id == first_section.id
    assert reordered_sections[1].position == 2


def test_reorder_rejects_section_from_another_courseMB(
    db_session,
    content_courseMB,
    content_userMB,
    allow_course_content_permissionsMB,
):

    another_course = CourseModelMB(
        title="Another Content Course",
        slug="another-content-course",
        description="Another course for reorder validation.",
        level="beginner",
        language="en",
        price=0,
        is_free=True,
        status="draft",
        visibility="public",
        created_by=content_userMB.id,
    )

    db_session.add(another_course)
    db_session.flush()

    first_section = CourseSectionModelMB(
        course_id=content_courseMB.id,
        title="First Section",
        position=1,
        is_published=False,
    )

    foreign_section = CourseSectionModelMB(
        course_id=another_course.id,
        title="Foreign Section",
        position=1,
        is_published=False,
    )

    db_session.add_all([
        first_section,
        foreign_section,
    ])

    db_session.flush()

    service = CourseSectionServiceMB(db_session)

    with pytest.raises(ValueError):

        service.reorder_course_sectionsMB(
            content_courseMB.id,
            ContentReorderSchemaMB(
                item_ids=[
                    first_section.id,
                    foreign_section.id,
                ]
            ),
            content_userMB.id,
        )


def test_section_cannot_be_deleted_when_it_contains_lessonsMB(
    db_session,
    content_courseMB,
    content_userMB,
    allow_course_content_permissionsMB,
):

    section = CourseSectionModelMB(
        course_id=content_courseMB.id,
        title="Section With Lesson",
        position=1,
        is_published=False,
    )

    db_session.add(section)
    db_session.flush()

    lesson = LessonModelMB(
        section_id=section.id,
        title="Existing Lesson",
        content="Lesson content",
        content_type="text",
        duration_minutes=10,
        position=1,
        is_preview=False,
        is_published=False,
    )

    db_session.add(lesson)
    db_session.flush()

    service = CourseSectionServiceMB(db_session)

    with pytest.raises(ValueError):

        service.delete_course_sectionMB(
            section.id,
            content_userMB.id,
        )


def test_create_lessonMB(
    db_session,
    content_courseMB,
    content_userMB,
    allow_course_content_permissionsMB,
):

    section = CourseSectionModelMB(
        course_id=content_courseMB.id,
        title="Introduction",
        position=1,
        is_published=True,
    )

    db_session.add(section)
    db_session.flush()

    service = LessonServiceMB(db_session)

    lesson = service.create_lessonMB(
        section.id,
        LessonCreateSchemaMB(
            title="What is Backend Development?",
            content="Backend development lesson content.",
            content_type="text",
            duration_minutes=15,
            is_preview=True,
        ),
        content_userMB.id,
    )

    assert lesson.id is not None
    assert lesson.section_id == section.id
    assert lesson.position == 1
    assert lesson.is_published is False
    assert lesson.is_preview is True


def test_create_video_lessonMB(
    db_session,
    content_courseMB,
    content_userMB,
    allow_course_content_permissionsMB,
):

    section = CourseSectionModelMB(
        course_id=content_courseMB.id,
        title="Video Section",
        position=1,
        is_published=True,
    )

    db_session.add(section)
    db_session.flush()

    service = LessonServiceMB(db_session)

    lesson = service.create_lessonMB(
        section.id,
        LessonCreateSchemaMB(
            title="FastAPI Introduction",
            content_type="video",
            video_url="https://example.com/video",
            duration_minutes=20,
        ),
        content_userMB.id,
    )

    assert lesson.content_type == "video"
    assert lesson.video_url == "https://example.com/video"


def test_lesson_positions_are_incrementedMB(
    db_session,
    content_courseMB,
    content_userMB,
    allow_course_content_permissionsMB,
):

    section = CourseSectionModelMB(
        course_id=content_courseMB.id,
        title="Lessons Section",
        position=1,
        is_published=True,
    )

    db_session.add(section)
    db_session.flush()

    service = LessonServiceMB(db_session)

    first_lesson = service.create_lessonMB(
        section.id,
        LessonCreateSchemaMB(
            title="First Lesson",
            content="First lesson content",
        ),
        content_userMB.id,
    )

    second_lesson = service.create_lessonMB(
        section.id,
        LessonCreateSchemaMB(
            title="Second Lesson",
            content="Second lesson content",
        ),
        content_userMB.id,
    )

    assert first_lesson.position == 1
    assert second_lesson.position == 2


def test_publish_lessonMB(
    db_session,
    content_courseMB,
    content_userMB,
    allow_course_content_permissionsMB,
):

    section = CourseSectionModelMB(
        course_id=content_courseMB.id,
        title="Published Section",
        position=1,
        is_published=True,
    )

    db_session.add(section)
    db_session.flush()

    lesson = LessonModelMB(
        section_id=section.id,
        title="Publishable Lesson",
        content="This is valid lesson content.",
        content_type="text",
        duration_minutes=10,
        position=1,
        is_preview=False,
        is_published=False,
    )

    db_session.add(lesson)
    db_session.flush()

    service = LessonServiceMB(db_session)

    published_lesson = service.publish_lessonMB(
        lesson.id,
        content_userMB.id,
    )

    assert published_lesson.is_published is True


def test_cannot_publish_lesson_before_sectionMB(
    db_session,
    content_courseMB,
    content_userMB,
    allow_course_content_permissionsMB,
):

    section = CourseSectionModelMB(
        course_id=content_courseMB.id,
        title="Unpublished Section",
        position=1,
        is_published=False,
    )

    db_session.add(section)
    db_session.flush()

    lesson = LessonModelMB(
        section_id=section.id,
        title="Lesson",
        content="Valid lesson content",
        content_type="text",
        duration_minutes=5,
        position=1,
        is_preview=False,
        is_published=False,
    )

    db_session.add(lesson)
    db_session.flush()

    service = LessonServiceMB(db_session)

    with pytest.raises(ValueError):

        service.publish_lessonMB(
            lesson.id,
            content_userMB.id,
        )


def test_reorder_lessonsMB(
    db_session,
    content_courseMB,
    content_userMB,
    allow_course_content_permissionsMB,
):

    section = CourseSectionModelMB(
        course_id=content_courseMB.id,
        title="Reorder Section",
        position=1,
        is_published=True,
    )

    db_session.add(section)
    db_session.flush()

    first_lesson = LessonModelMB(
        section_id=section.id,
        title="First Lesson",
        content="First lesson content",
        content_type="text",
        duration_minutes=5,
        position=1,
        is_published=False,
    )

    second_lesson = LessonModelMB(
        section_id=section.id,
        title="Second Lesson",
        content="Second lesson content",
        content_type="text",
        duration_minutes=5,
        position=2,
        is_published=False,
    )

    db_session.add_all([
        first_lesson,
        second_lesson,
    ])

    db_session.flush()

    service = LessonServiceMB(db_session)

    reordered_lessons = service.reorder_lessonsMB(
        section.id,
        ContentReorderSchemaMB(
            item_ids=[
                second_lesson.id,
                first_lesson.id,
            ]
        ),
        content_userMB.id,
    )

    assert reordered_lessons[0].id == second_lesson.id
    assert reordered_lessons[0].position == 1
    assert reordered_lessons[1].id == first_lesson.id
    assert reordered_lessons[1].position == 2


def test_preview_lesson_accessMB(
    db_session,
    content_courseMB,
):

    content_courseMB.status = "published"

    section = CourseSectionModelMB(
        course_id=content_courseMB.id,
        title="Preview Section",
        position=1,
        is_published=True,
    )

    db_session.add(section)
    db_session.flush()

    lesson = LessonModelMB(
        section_id=section.id,
        title="Preview Lesson",
        content="Preview content",
        content_type="text",
        duration_minutes=5,
        position=1,
        is_preview=True,
        is_published=True,
    )

    db_session.add(lesson)
    db_session.flush()

    service = LessonServiceMB(db_session)

    result = service.get_lesson_detailsMB(
        lesson.id,
        user_id=None,
    )

    assert result.id == lesson.id


def test_non_preview_lesson_is_not_publicly_accessibleMB(
    db_session,
    content_courseMB,
):

    content_courseMB.status = "published"

    section = CourseSectionModelMB(
        course_id=content_courseMB.id,
        title="Private Lesson Section",
        position=1,
        is_published=True,
    )

    db_session.add(section)
    db_session.flush()

    lesson = LessonModelMB(
        section_id=section.id,
        title="Private Lesson",
        content="Private lesson content",
        content_type="text",
        duration_minutes=5,
        position=1,
        is_preview=False,
        is_published=True,
    )

    db_session.add(lesson)
    db_session.flush()

    service = LessonServiceMB(db_session)

    with pytest.raises(Exception):

        service.get_lesson_detailsMB(
            lesson.id,
            user_id=None,
        )


def test_add_lesson_materialMB(
    db_session,
    content_courseMB,
    content_userMB,
    allow_course_content_permissionsMB,
):

    section = CourseSectionModelMB(
        course_id=content_courseMB.id,
        title="Materials Section",
        position=1,
        is_published=True,
    )

    db_session.add(section)
    db_session.flush()

    lesson = LessonModelMB(
        section_id=section.id,
        title="Material Lesson",
        content="Lesson content",
        content_type="text",
        duration_minutes=5,
        position=1,
        is_published=True,
        is_preview=True,
    )

    db_session.add(lesson)
    db_session.flush()

    service = LessonMaterialServiceMB(db_session)

    material = service.add_lesson_materialMB(
        lesson.id,
        LessonMaterialCreateSchemaMB(
            title="Course PDF",
            file_url="https://example.com/course.pdf",
            file_type="pdf",
            file_size=1024,
        ),
        content_userMB.id,
    )

    assert material.id is not None
    assert material.lesson_id == lesson.id
    assert material.file_type == "pdf"


def test_lesson_cannot_be_deleted_when_materials_existMB(
    db_session,
    content_courseMB,
    content_userMB,
    allow_course_content_permissionsMB,
):

    section = CourseSectionModelMB(
        course_id=content_courseMB.id,
        title="Protected Materials Section",
        position=1,
        is_published=True,
    )

    db_session.add(section)
    db_session.flush()

    lesson = LessonModelMB(
        section_id=section.id,
        title="Protected Lesson",
        content="Lesson content",
        content_type="text",
        duration_minutes=5,
        position=1,
        is_published=False,
    )

    db_session.add(lesson)
    db_session.flush()

    service = LessonMaterialServiceMB(db_session)

    service.add_lesson_materialMB(
        lesson.id,
        LessonMaterialCreateSchemaMB(
            title="Important PDF",
            file_url="https://example.com/important.pdf",
            file_type="pdf",
            file_size=2000,
        ),
        content_userMB.id,
    )

    lesson_service = LessonServiceMB(db_session)

    with pytest.raises(ValueError):

        lesson_service.delete_lessonMB(
            lesson.id,
            content_userMB.id,
        )


def test_publish_course_requires_published_section_and_lessonMB(
    db_session,
    content_courseMB,
    content_userMB,
    allow_course_content_permissionsMB,
):

    service = CourseSectionServiceMB(db_session)

    with pytest.raises(ValueError):

        service.publish_courseMB(
            content_courseMB.id,
            content_userMB.id,
        )


def test_publish_course_after_publishing_contentMB(
    db_session,
    content_courseMB,
    content_userMB,
    allow_course_content_permissionsMB,
):

    section = CourseSectionModelMB(
        course_id=content_courseMB.id,
        title="Ready Section",
        position=1,
        is_published=True,
    )

    db_session.add(section)
    db_session.flush()

    lesson = LessonModelMB(
        section_id=section.id,
        title="Ready Lesson",
        content="A complete lesson with content.",
        content_type="text",
        duration_minutes=10,
        position=1,
        is_preview=False,
        is_published=True,
    )

    db_session.add(lesson)
    db_session.flush()

    service = CourseSectionServiceMB(db_session)

    published_course = service.publish_courseMB(
        content_courseMB.id,
        content_userMB.id,
    )

    assert published_course.status == "published"
    assert published_course.published_at is not None
