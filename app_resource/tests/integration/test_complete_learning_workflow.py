import asyncio
from decimal import Decimal
from io import BytesIO

from starlette.datastructures import Headers, UploadFile

from app_resource.core.exceptions import BusinessErrorMB
from app_resource.models.notification import NotificationModelMB
from app_resource.models.role import RoleModelMB
from app_resource.models.user import UserModelMB
from app_resource.schemas.assignment import AssignmentCreateSchemaMB
from app_resource.schemas.certificate import CertificateVerificationResponseSchemaMB
from app_resource.schemas.course import (
    CourseCreateSchemaMB,
    CourseInstructorAssignmentSchemaMB,
)
from app_resource.schemas.course_communication import (
    AnnouncementCreateSchemaMB,
    DiscussionReplyCreateSchemaMB,
    DiscussionThreadCreateSchemaMB,
)
from app_resource.schemas.course_content import (
    CourseSectionCreateSchemaMB,
    CourseSectionUpdateSchemaMB,
    LessonCreateSchemaMB,
    LessonMaterialCreateSchemaMB,
)
from app_resource.schemas.grade import GradeCreateSchemaMB
from app_resource.schemas.submission import SubmissionCreateSchemaMB
from app_resource.services.assignment_service import AssignmentServiceMB
from app_resource.services.authorization_service import AuthorizationServiceMB
from app_resource.services.certificate_service import CertificateServiceMB
from app_resource.services.course_communication_service import (
    AnnouncementServiceMB,
    DiscussionServiceMB,
)
from app_resource.services.course_content_service import (
    CourseSectionServiceMB,
    LessonMaterialServiceMB,
    LessonServiceMB,
)
from app_resource.services.course_service import CourseServiceMB
from app_resource.services.enrollment_service import EnrollmentServiceMB
from app_resource.services.file_service import FileServiceMB
from app_resource.services.grading_service import GradingServiceMB
from app_resource.services.learning_progress_service import (
    LearningProgressServiceMB,
)
from app_resource.services.notification_service import NotificationServiceMB
from app_resource.services.submission_service import SubmissionServiceMB

def create_workflow_userMB(
    db_session,
    username: str,
):

    user = UserModelMB(
        username=username,
        email=f"{username}@example.com",
        hashed_password=None,
        first_name="Workflow",
        last_name="User",
        is_active=True,
        is_verified=True,
    )

    db_session.add(user)
    db_session.flush()

    return user

def test_complete_learning_workflowMB(
    db_session,
    monkeypatch,
    tmp_path,
):

    monkeypatch.setenv(
        "HII_LEARN_STORAGE_PATH",
        str(tmp_path),
    )

    monkeypatch.setattr(
        AuthorizationServiceMB,
        "check_user_permissionMB",
        lambda self, user_id, permission_code, scope_type="system", scope_id=None: True,
    )

    admin = create_workflow_userMB(
        db_session,
        "workflow_admin",
    )

    instructor = create_workflow_userMB(
        db_session,
        "workflow_instructor",
    )

    student = create_workflow_userMB(
        db_session,
        "workflow_student",
    )

    instructor_role = RoleModelMB(
        name="Workflow Instructor",
        code="instructor",
        description="Course instructor role",
        scope_type="course",
        is_system=True,
        is_active=True,
    )

    student_role = RoleModelMB(
        name="Workflow Student",
        code="student",
        description="Course student role",
        scope_type="course",
        is_system=True,
        is_active=True,
    )

    db_session.add_all([
        instructor_role,
        student_role,
    ])

    db_session.flush()

    course_service = CourseServiceMB(
        db_session
    )

    course = course_service.create_courseMB(
        course_data=CourseCreateSchemaMB(
            title="Complete Workflow Course",
            description=(
                "A complete course used to verify the learning workflow."
            ),
            short_description="Workflow integration course",
            level="beginner",
            language="en",
            price=Decimal("0.00"),
            is_free=True,
            visibility="public",
        ),
        created_by=admin.id,
    )

    instructor_assignment = (
        course_service.assign_instructorMB(
            course_id=course.id,
            assignment_data=CourseInstructorAssignmentSchemaMB(
                user_id=instructor.id,
                role_code="instructor",
            ),
            assigned_by_user_id=admin.id,
        )
    )

    assert instructor_assignment.is_active is True

    section_service = CourseSectionServiceMB(
        db_session
    )

    section = section_service.create_course_sectionMB(
        course_id=course.id,
        section_data=CourseSectionCreateSchemaMB(
            title="Introduction",
            description="Introduction to the course.",
        ),
        user_id=instructor.id,
    )

    section = section_service.update_course_sectionMB(
        section_id=section.id,
        update_data=CourseSectionUpdateSchemaMB(
            is_published=True,
        ),
        user_id=instructor.id,
    )

    assert section.is_published is True

    lesson_service = LessonServiceMB(
        db_session
    )

    lesson = lesson_service.create_lessonMB(
        section_id=section.id,
        lesson_data=LessonCreateSchemaMB(
            title="First Lesson",
            description="First workflow lesson.",
            content="This lesson contains the required learning content.",
            content_type="text",
            duration_minutes=15,
            is_preview=False,
        ),
        user_id=instructor.id,
    )

    lesson = lesson_service.publish_lessonMB(
        lesson_id=lesson.id,
        user_id=instructor.id,
    )

    assert lesson.is_published is True

    course = section_service.publish_courseMB(
        course_id=course.id,
        user_id=instructor.id,
    )

    assert course.status == "published"

    uploaded_file = UploadFile(
        file=BytesIO(
            b"%PDF-1.4\n"
            b"% Hii Learn workflow test document\n"
        ),
        filename="workflow-material.pdf",
        headers=Headers({
            "content-type": "application/pdf",
        }),
    )

    file_upload_result = asyncio.run(
        FileServiceMB(db_session).upload_learning_fileMB(
            uploaded_file=uploaded_file,
            uploaded_by=instructor.id,
        )
    )

    material = LessonMaterialServiceMB(
        db_session
    ).add_lesson_materialMB(
        lesson_id=lesson.id,
        material_data=LessonMaterialCreateSchemaMB(
            title="Workflow PDF Material",
            file_url=file_upload_result.file_url,
            file_type="pdf",
            file_size=file_upload_result.file.file_size,
        ),
        user_id=instructor.id,
    )

    assert material.id is not None
    assert material.file_url == file_upload_result.file_url

    enrollment = EnrollmentServiceMB(
        db_session
    ).enroll_student_in_courseMB(
        course_id=course.id,
        student_id=student.id,
    )

    assert enrollment.status == "active"

    progress_service = LearningProgressServiceMB(
        db_session
    )

    progress_service.record_lesson_accessMB(
        lesson_id=lesson.id,
        student_id=student.id,
    )

    progress = progress_service.mark_lesson_as_completedMB(
        lesson_id=lesson.id,
        student_id=student.id,
    )

    assert progress.is_completed is True

    assignment_service = AssignmentServiceMB(
        db_session
    )

    assignment = assignment_service.create_assignmentMB(
        course_id=course.id,
        assignment_data=AssignmentCreateSchemaMB(
            title="Workflow Assignment",
            description="Assignment for integration testing.",
            instructions="Submit a short explanation of the lesson.",
            lesson_id=lesson.id,
            max_score=Decimal("100.00"),
            due_date=None,
            allow_late_submission=False,
            allow_resubmission=False,
            max_attempts=1,
        ),
        created_by=instructor.id,
    )

    assignment = assignment_service.publish_assignmentMB(
        assignment_id=assignment.id,
        requesting_user_id=instructor.id,
    )

    assert assignment.status == "published"

    submission = SubmissionServiceMB(
        db_session
    ).submit_assignmentMB(
        assignment_id=assignment.id,
        submission_data=SubmissionCreateSchemaMB(
            text_answer="This is the completed workflow assignment.",
            file_ids=[],
        ),
        student_id=student.id,
    )

    assert submission.status == "submitted"
    assert submission.attempt_number == 1

    grade = GradingServiceMB(
        db_session
    ).grade_submissionMB(
        submission_id=submission.id,
        grade_data=GradeCreateSchemaMB(
            score=Decimal("95.00"),
            feedback="Good work.",
        ),
        graded_by=instructor.id,
    )

    assert grade.score == Decimal("95.00")

    announcement_service = AnnouncementServiceMB(
        db_session
    )

    announcement = announcement_service.create_course_announcementMB(
        course_id=course.id,
        announcement_data=AnnouncementCreateSchemaMB(
            title="Workflow Announcement",
            content="The course announcement has been published.",
        ),
        created_by=instructor.id,
    )

    announcement = announcement_service.publish_course_announcementMB(
        announcement_id=announcement.id,
        requesting_user_id=instructor.id,
    )

    assert announcement.is_published is True

    discussion_service = DiscussionServiceMB(
        db_session
    )

    thread = discussion_service.create_discussion_threadMB(
        course_id=course.id,
        thread_data=DiscussionThreadCreateSchemaMB(
            lesson_id=lesson.id,
            title="Workflow Discussion",
            content="This discussion belongs to the completed workflow.",
        ),
        created_by=student.id,
    )

    reply = discussion_service.create_discussion_replyMB(
        thread_id=thread.id,
        reply_data=DiscussionReplyCreateSchemaMB(
            content="This is a reply to the workflow discussion.",
        ),
        created_by=student.id,
    )

    assert reply.thread_id == thread.id

    completed_enrollment = CertificateServiceMB(
        db_session
    ).complete_student_courseMB(
        course_id=course.id,
        student_id=student.id,
    )

    assert completed_enrollment.status == "completed"
    assert completed_enrollment.completed_at is not None

    certificate_service = CertificateServiceMB(
        db_session
    )

    certificate = certificate_service.issue_course_certificateMB(
        course_id=course.id,
        student_id=student.id,
    )

    assert certificate.id is not None
    assert certificate.status == "active"
    assert certificate.certificate_number
    assert certificate.verification_code

    verification = certificate_service.verify_certificateMB(
        verification_code=certificate.verification_code
    )

    assert verification["is_valid"] is True
    assert verification["certificate_number"] == certificate.certificate_number
    assert verification["course_title"] == course.title
    assert verification["status"] == "active"
    assert verification["student_name"] is None

    notifications = (
        db_session.query(NotificationModelMB)
        .filter(
            NotificationModelMB.user_id == student.id
        )
        .all()
    )

    notification_types = {
        notification.notification_type
        for notification in notifications
    }

    expected_notification_types = {
        "enrollment_confirmation",
        "assignment_published",
        "submission_confirmation",
        "assignment_graded",
        "instructor_feedback",
        "course_announcement",
        "course_completed",
        "certificate_issued",
    }

    assert expected_notification_types.issubset(
        notification_types
    )

    event_keys = [
        notification.event_key
        for notification in notifications
        if notification.event_key is not None
    ]

    assert len(event_keys) == len(set(event_keys))

    student_notifications = NotificationServiceMB(
        db_session
    ).get_user_notificationsMB(
        user_id=student.id,
        page=1,
        page_size=100,
    )

    assert student_notifications["total"] >= len(
        expected_notification_types
    )