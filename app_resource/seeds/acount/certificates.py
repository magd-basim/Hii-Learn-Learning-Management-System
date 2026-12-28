from datetime import datetime, timezone

from sqlalchemy import select

from app_resource.core.exceptions import (
    CourseCompletionNotAllowedErrorMB,
)
from app_resource.models.certificate import CertificateModelMB
from app_resource.models.course import CourseModelMB
from app_resource.models.enrollment import EnrollmentModelMB
from app_resource.models.user import UserModelMB
from app_resource.repositories.certificate_repository import (
    CertificateRepositoryMB,
)
from app_resource.repositories.stored_file_repository import (
    StoredFileRepositoryMB,
)
from app_resource.services.certificate_service import (
    CertificateServiceMB,
)


SEED_STUDENT_EMAILS_MB = (
    "ali.student@hii-learn.local",
    "sara.student@hii-learn.local",
)

SEED_COURSE_SLUGS_MB = (
    "python-backend-development",
    "sql-database-fundamentals",
    "modern-frontend-development",
)


def _record_seed_resultMB(
    contextMB,
    keyMB: str,
    createdMB: bool,
) -> None:

    targetMB = (
        contextMB.createdMB
        if createdMB
        else contextMB.skippedMB
    )

    targetMB[keyMB] = targetMB.get(keyMB, 0) + 1


def seed_certificatesMB(contextMB) -> None:

    dbMB = contextMB.dbMB

    certificate_serviceMB = CertificateServiceMB(dbMB)

    certificate_repositoryMB = CertificateRepositoryMB(dbMB)

    file_repositoryMB = StoredFileRepositoryMB(dbMB)

    studentsMB = list(
        dbMB.scalars(
            select(UserModelMB).where(
                UserModelMB.email.in_(SEED_STUDENT_EMAILS_MB)
            )
        ).all()
    )

    coursesMB = list(
        dbMB.scalars(
            select(CourseModelMB).where(
                CourseModelMB.slug.in_(SEED_COURSE_SLUGS_MB)
            )
        ).all()
    )

    students_by_emailMB = {
        studentMB.email: studentMB
        for studentMB in studentsMB
    }

    courses_by_slugMB = {
        courseMB.slug: courseMB
        for courseMB in coursesMB
    }

    for emailMB in SEED_STUDENT_EMAILS_MB:

        studentMB = students_by_emailMB.get(emailMB)

        if not studentMB:
            _record_seed_resultMB(
                contextMB,
                "certificates",
                False,
            )
            continue

        for slugMB in SEED_COURSE_SLUGS_MB:

            courseMB = courses_by_slugMB.get(slugMB)

            if not courseMB:
                _record_seed_resultMB(
                    contextMB,
                    "certificates",
                    False,
                )
                continue

            existing_certificateMB = (
                certificate_repositoryMB.get_student_course_certificateMB(
                    student_id=studentMB.id,
                    course_id=courseMB.id,
                )
            )

            if existing_certificateMB:
                _record_seed_resultMB(
                    contextMB,
                    "certificates",
                    False,
                )
                continue

            enrollmentMB = dbMB.scalar(
                select(EnrollmentModelMB).where(
                    EnrollmentModelMB.student_id == studentMB.id,
                    EnrollmentModelMB.course_id == courseMB.id,
                    EnrollmentModelMB.status.in_(
                        ("active", "completed")
                    ),
                )
            )

            if not enrollmentMB:
                _record_seed_resultMB(
                    contextMB,
                    "certificates",
                    False,
                )
                continue

            try:
                eligibilityMB = (
                    certificate_serviceMB
                    .check_course_completion_eligibilityMB(
                        student_id=studentMB.id,
                        course_id=courseMB.id,
                    )
                )

            except CourseCompletionNotAllowedErrorMB:
                _record_seed_resultMB(
                    contextMB,
                    "certificates",
                    False,
                )
                continue

            issued_atMB = datetime.now(timezone.utc)

            enrollmentMB.status = "completed"
            enrollmentMB.completed_at = issued_atMB

            certificate_numberMB = (
                certificate_serviceMB
                .generate_certificate_numberMB()
            )

            verification_codeMB = (
                __import__("secrets").token_urlsafe(32)
            )

            student_nameMB = (
                f"{studentMB.first_name} {studentMB.last_name}"
            )

            pdf_contentMB = (
                certificate_serviceMB.generate_certificate_pdfMB(
                    student_name=student_nameMB,
                    course_title=courseMB.title,
                    certificate_number=certificate_numberMB,
                    verification_code=verification_codeMB,
                    issued_at=issued_atMB,
                )
            )

            original_nameMB = (
                f"certificate-{certificate_numberMB}.pdf"
            )

            storage_serviceMB = (
                certificate_serviceMB.storage_service
            )

            stored_nameMB = (
                storage_serviceMB.generate_unique_file_nameMB(
                    original_nameMB
                )
            )

            storage_pathMB = storage_serviceMB.upload_fileMB(
                file_content=pdf_contentMB,
                stored_name=stored_nameMB,
            )

            contextMB.created_filesMB.append(
                (storage_serviceMB, storage_pathMB)
            )

            stored_fileMB = (
                file_repositoryMB.create_file_recordMB({
                    "uploaded_by": studentMB.id,
                    "original_name": original_nameMB,
                    "stored_name": stored_nameMB,
                    "storage_path": storage_pathMB,
                    "mime_type": "application/pdf",
                    "file_extension": ".pdf",
                    "file_size": len(pdf_contentMB),
                    "storage_provider": "local",
                })
            )

            certificate_repositoryMB.create_certificateMB({
                "student_id": studentMB.id,
                "course_id": courseMB.id,
                "enrollment_id": eligibilityMB["enrollment"].id,
                "certificate_number": certificate_numberMB,
                "verification_code": verification_codeMB,
                "issued_at": issued_atMB,
                "certificate_file_url": (
                    storage_serviceMB.get_file_urlMB(
                        stored_fileMB.id
                    )
                ),
                "status": "active",
                "revoked_at": None,
                "revocation_reason": None,
            })

            _record_seed_resultMB(
                contextMB,
                "certificates",
                True,
            )
