from datetime import datetime, timezone
from io import BytesIO
from secrets import token_hex, token_urlsafe
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app_resource.core.exceptions import (
    CertificateAlreadyIssuedErrorMB,
    CertificateNotFoundErrorMB,
    CourseCompletionNotAllowedErrorMB,
    CourseNotFoundErrorMB,
    PermissionDeniedErrorMB,
    ResourceAccessDeniedErrorMB,
)
from app_resource.models.course import CourseModelMB
from app_resource.models.user import UserModelMB
from app_resource.repositories.assignment_repository import (
    AssignmentRepositoryMB,
)
from app_resource.repositories.certificate_repository import (
    CertificateRepositoryMB,
)
from app_resource.repositories.enrollment_repository import (
    EnrollmentRepositoryMB,
)
from app_resource.repositories.grade_repository import (
    GradeRepositoryMB,
)
from app_resource.repositories.stored_file_repository import (
    StoredFileRepositoryMB,
)
from app_resource.repositories.submission_repository import (
    SubmissionRepositoryMB,
)
from app_resource.repositories.learning_progress_repository import (
    LearningProgressRepositoryMB,
)
from app_resource.services.authorization_service import (
    AuthorizationServiceMB,
)
from app_resource.services.storage_service import StorageServiceMB

class CertificateServiceMB:

    def __init__(self, db: Session):

        self.db = db
        self.certificate_repository = CertificateRepositoryMB(db)
        self.enrollment_repository = EnrollmentRepositoryMB(db)
        self.assignment_repository = AssignmentRepositoryMB(db)
        self.submission_repository = SubmissionRepositoryMB(db)
        self.grade_repository = GradeRepositoryMB(db)
        self.progress_repository = LearningProgressRepositoryMB(db)
        self.file_repository = StoredFileRepositoryMB(db)
        self.authorization_service = AuthorizationServiceMB(db)
        self.storage_service = StorageServiceMB()

    def get_courseMB(
        self,
        course_id: int,
    ):

        course = self.db.get(
            CourseModelMB,
            course_id,
        )

        if not course:
            raise CourseNotFoundErrorMB(
                "Course not found"
            )

        return course

    def get_certificateMB(
        self,
        certificate_id: int,
    ):

        certificate = (
            self.certificate_repository.get_certificate_by_idMB(
                certificate_id
            )
        )

        if not certificate:
            raise CertificateNotFoundErrorMB(
                "Certificate not found"
            )

        return certificate

    def get_student_enrollmentMB(
        self,
        student_id: int,
        course_id: int,
    ):

        enrollment = (
            self.enrollment_repository.get_student_course_enrollmentMB(
                student_id=student_id,
                course_id=course_id,
            )
        )

        if not enrollment:
            raise CourseCompletionNotAllowedErrorMB(
                "Student enrollment was not found"
            )

        if enrollment.status not in ("active", "completed"):
            raise CourseCompletionNotAllowedErrorMB(
                "Student enrollment is not eligible for course completion"
            )

        return enrollment

    def get_course_assignmentsMB(
        self,
        course_id: int,
    ):

        page = 1
        page_size = 100
        all_assignments = []

        while True:

            assignments, total = (
                self.assignment_repository.get_assignments_by_courseMB(
                    course_id=course_id,
                    page=page,
                    page_size=page_size,
                    published_only=False,
                )
            )

            all_assignments.extend(
                assignments
            )

            if len(all_assignments) >= total:
                break

            page += 1

        return [
            assignment
            for assignment in all_assignments
            if assignment.status in ("published", "closed")
        ]

    def check_course_completion_eligibilityMB(
        self,
        student_id: int,
        course_id: int,
    ):

        course = self.get_courseMB(
            course_id
        )

        if course.status != "published":
            raise CourseCompletionNotAllowedErrorMB(
                "Only published courses can be completed"
            )

        enrollment = self.get_student_enrollmentMB(
            student_id=student_id,
            course_id=course_id,
        )

        total_lessons = (
            self.progress_repository.get_course_lesson_countMB(
                course_id
            )
        )

        if total_lessons <= 0:
            raise CourseCompletionNotAllowedErrorMB(
                "The course does not contain published lessons"
            )

        completed_lessons = (
            self.progress_repository.get_completed_lesson_countMB(
                student_id=student_id,
                course_id=course_id,
            )
        )

        if completed_lessons < total_lessons:
            raise CourseCompletionNotAllowedErrorMB(
                "All published course lessons must be completed"
            )

        assignments = self.get_course_assignmentsMB(
            course_id
        )

        for assignment in assignments:

            latest_submission = (
                self.submission_repository.get_latest_submissionMB(
                    assignment_id=assignment.id,
                    student_id=student_id,
                )
            )

            if not latest_submission:
                raise CourseCompletionNotAllowedErrorMB(
                    "Every published assignment must have a student submission"
                )

            grade = self.grade_repository.get_grade_by_submissionMB(
                latest_submission.id
            )

            if not grade:
                raise CourseCompletionNotAllowedErrorMB(
                    "Every required assignment submission must be graded"
                )

        return {
            "course": course,
            "enrollment": enrollment,
            "total_lessons": total_lessons,
            "completed_lessons": completed_lessons,
            "assignments": assignments,
        }

    def complete_student_courseMB(
        self,
        course_id: int,
        student_id: int,
    ):

        try:

            eligibility = (
                self.check_course_completion_eligibilityMB(
                    student_id=student_id,
                    course_id=course_id,
                )
            )

            enrollment = eligibility["enrollment"]

            if enrollment.status == "completed":
                return enrollment

            completed_at = datetime.now(
                timezone.utc
            )

            self.enrollment_repository.update_enrollment_statusMB(
                enrollment=enrollment,
                update_data={
                    "status": "completed",
                    "completed_at": completed_at,
                },
            )

            self.db.commit()
            self.db.refresh(enrollment)

            return enrollment

        except Exception:

            self.db.rollback()
            raise

    def generate_certificate_numberMB(self) -> str:

        current_year = datetime.now(
            timezone.utc
        ).year

        return (
            f"HII-{current_year}-"
            f"{token_hex(6).upper()}"
        )

    def generate_certificate_pdfMB(
        self,
        student_name: str,
        course_title: str,
        certificate_number: str,
        verification_code: str,
        issued_at: datetime,
    ) -> bytes:

        buffer = BytesIO()

        document = SimpleDocTemplate(
            buffer,
            pagesize=landscape(A4),
            rightMargin=25 * mm,
            leftMargin=25 * mm,
            topMargin=20 * mm,
            bottomMargin=20 * mm,
            title="Hii Learn Certificate",
            author="Hii Learn",
        )

        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            "CertificateTitleMB",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=30,
            leading=38,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#17365D"),
            spaceAfter=18,
        )

        subtitle_style = ParagraphStyle(
            "CertificateSubtitleMB",
            parent=styles["Normal"],
            fontSize=15,
            leading=22,
            alignment=TA_CENTER,
            spaceAfter=12,
        )

        student_style = ParagraphStyle(
            "CertificateStudentMB",
            parent=styles["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=24,
            leading=32,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#17365D"),
            spaceBefore=12,
            spaceAfter=12,
        )

        course_style = ParagraphStyle(
            "CertificateCourseMB",
            parent=styles["Heading2"],
            fontSize=19,
            leading=26,
            alignment=TA_CENTER,
            spaceAfter=18,
        )

        normal_center = ParagraphStyle(
            "CertificateNormalCenterMB",
            parent=styles["Normal"],
            fontSize=12,
            leading=20,
            alignment=TA_CENTER,
        )

        story = [
            Spacer(1, 12 * mm),
            Paragraph(
                "HII LEARN",
                title_style,
            ),
            Paragraph(
                "CERTIFICATE OF COMPLETION",
                subtitle_style,
            ),
            Spacer(1, 8 * mm),
            Paragraph(
                "This certificate is proudly presented to",
                normal_center,
            ),
            Spacer(1, 5 * mm),
            Paragraph(
                escape(student_name),
                student_style,
            ),
            Paragraph(
                "For successfully completing the course",
                normal_center,
            ),
            Spacer(1, 4 * mm),
            Paragraph(
                escape(course_title),
                course_style,
            ),
            Paragraph(
                f"Issued on {issued_at.strftime('%Y-%m-%d')}",
                normal_center,
            ),
            Spacer(1, 10 * mm),
        ]

        verification_table = Table(
            [
                [
                    "Certificate Number",
                    certificate_number,
                ],
                [
                    "Verification Code",
                    verification_code,
                ],
            ],
            colWidths=[
                48 * mm,
                100 * mm,
            ],
        )

        verification_table.setStyle(
            TableStyle([
                (
                    "BACKGROUND",
                    (0, 0),
                    (0, -1),
                    colors.HexColor("#EAF0F8"),
                ),
                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, -1),
                    colors.HexColor("#17365D"),
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.HexColor("#B7C9E2"),
                ),
                (
                    "PADDING",
                    (0, 0),
                    (-1, -1),
                    9,
                ),
            ])
        )

        story.append(
            verification_table
        )

        document.build(story)

        return buffer.getvalue()

    def issue_course_certificateMB(
        self,
        course_id: int,
        student_id: int,
    ):

        storage_path = None

        try:

            eligibility = (
                self.check_course_completion_eligibilityMB(
                    student_id=student_id,
                    course_id=course_id,
                )
            )

            enrollment = eligibility["enrollment"]

            if enrollment.status != "completed":
                raise CourseCompletionNotAllowedErrorMB(
                    "Complete the course before requesting its certificate"
                )

            existing_certificate = (
                self.certificate_repository.get_student_course_certificateMB(
                    student_id=student_id,
                    course_id=course_id,
                )
            )

            if existing_certificate:
                raise CertificateAlreadyIssuedErrorMB(
                    "A certificate has already been issued for this course"
                )

            student = self.db.get(
                UserModelMB,
                student_id,
            )

            if not student:
                raise CourseCompletionNotAllowedErrorMB(
                    "Student account was not found"
                )

            course = eligibility["course"]

            issued_at = datetime.now(
                timezone.utc
            )

            certificate_number = (
                self.generate_certificate_numberMB()
            )

            verification_code = token_urlsafe(32)

            student_name = (
                f"{student.first_name} {student.last_name}"
            )

            pdf_content = self.generate_certificate_pdfMB(
                student_name=student_name,
                course_title=course.title,
                certificate_number=certificate_number,
                verification_code=verification_code,
                issued_at=issued_at,
            )

            original_name = (
                f"certificate-{certificate_number}.pdf"
            )

            stored_name = (
                self.storage_service.generate_unique_file_nameMB(
                    original_name
                )
            )

            storage_path = self.storage_service.upload_fileMB(
                file_content=pdf_content,
                stored_name=stored_name,
            )

            stored_file = self.file_repository.create_file_recordMB({
                "uploaded_by": student_id,
                "original_name": original_name,
                "stored_name": stored_name,
                "storage_path": storage_path,
                "mime_type": "application/pdf",
                "file_extension": ".pdf",
                "file_size": len(pdf_content),
                "storage_provider": "local",
            })

            certificate = (
                self.certificate_repository.create_certificateMB({
                    "student_id": student_id,
                    "course_id": course_id,
                    "enrollment_id": enrollment.id,
                    "certificate_number": certificate_number,
                    "verification_code": verification_code,
                    "issued_at": issued_at,
                    "certificate_file_url": (
                        f"/api/v1/files/{stored_file.id}/download"
                    ),
                    "status": "active",
                    "revoked_at": None,
                    "revocation_reason": None,
                })
            )

            self.db.commit()
            self.db.refresh(certificate)

            return certificate

        except IntegrityError:

            self.db.rollback()

            if storage_path:
                self.storage_service.delete_fileMB(
                    storage_path
                )

            existing_certificate = (
                self.certificate_repository.get_student_course_certificateMB(
                    student_id=student_id,
                    course_id=course_id,
                )
            )

            if existing_certificate:
                raise CertificateAlreadyIssuedErrorMB(
                    "A certificate already exists for this student and course"
                )

            raise

        except Exception:

            self.db.rollback()

            if storage_path:
                self.storage_service.delete_fileMB(
                    storage_path
                )

            raise

    def get_student_certificatesMB(
        self,
        student_id: int,
    ):

        return self.certificate_repository.get_student_certificatesMB(
            student_id
        )

    def is_course_staffMB(
        self,
        user_id: int,
        course_id: int,
    ) -> bool:

        if self.authorization_service.check_user_roleMB(
            user_id=user_id,
            role_code="instructor",
            scope_type="course",
            scope_id=course_id,
        ):
            return True

        if self.authorization_service.check_user_roleMB(
            user_id=user_id,
            role_code="assistant_instructor",
            scope_type="course",
            scope_id=course_id,
        ):
            return True

        return self.authorization_service.check_user_permissionMB(
            user_id=user_id,
            permission_code="course.read",
            scope_type="system",
            scope_id=None,
        )

    def get_certificate_detailsMB(
        self,
        certificate_id: int,
        requesting_user_id: int,
    ):

        certificate = self.get_certificateMB(
            certificate_id
        )

        if certificate.student_id == requesting_user_id:
            return certificate

        if not self.is_course_staffMB(
            user_id=requesting_user_id,
            course_id=certificate.course_id,
        ):
            raise ResourceAccessDeniedErrorMB(
                "You cannot access this certificate"
            )

        return certificate

    def verify_certificateMB(
        self,
        verification_code: str,
    ):

        certificate = (
            self.certificate_repository.get_certificate_by_verification_codeMB(
                verification_code
            )
        )

        if not certificate:

            return {
                "is_valid": False,
                "certificate_number": None,
                "course_title": None,
                "student_name": None,
                "issued_at": None,
                "status": None,
            }

        course = self.get_courseMB(
            certificate.course_id
        )

        student = self.db.get(
            UserModelMB,
            certificate.student_id,
        )

        is_valid = certificate.status == "active"

        student_name = None

        if student:
            student_name = (
                f"{student.first_name} {student.last_name}"
            )

        return {
            "is_valid": is_valid,
            "certificate_number": certificate.certificate_number,
            "course_title": course.title,
            "student_name": student_name,
            "issued_at": certificate.issued_at,
            "status": certificate.status,
        }

    def is_system_adminMB(
        self,
        user_id: int,
    ) -> bool:

        if self.authorization_service.check_user_roleMB(
            user_id=user_id,
            role_code="super_admin",
            scope_type="system",
            scope_id=None,
        ):
            return True

        return self.authorization_service.check_user_roleMB(
            user_id=user_id,
            role_code="admin",
            scope_type="system",
            scope_id=None,
        )

    def revoke_certificateMB(
        self,
        certificate_id: int,
        requesting_user_id: int,
        revocation_data=None,
    ):

        if not self.is_system_adminMB(
            requesting_user_id
        ):
            raise PermissionDeniedErrorMB(
                "Only system administrators can revoke certificates"
            )

        certificate = self.get_certificateMB(
            certificate_id
        )

        if certificate.status == "revoked":
            return certificate

        reason = None

        if revocation_data is not None:
            reason = revocation_data.reason

        try:

            certificate = (
                self.certificate_repository.update_certificate_statusMB(
                    certificate=certificate,
                    update_data={
                        "status": "revoked",
                        "revoked_at": datetime.now(timezone.utc),
                        "revocation_reason": reason,
                    },
                )
            )

            self.db.commit()
            self.db.refresh(certificate)

            return certificate

        except Exception:

            self.db.rollback()
            raise