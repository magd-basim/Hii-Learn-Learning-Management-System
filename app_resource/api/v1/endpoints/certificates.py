from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app_resource.api.dependencies import (
    get_current_authenticated_userMB,
    get_db_sessionMB,
)
from app_resource.models.user import UserModelMB
from app_resource.schemas.certificate import (
    CertificateResponseSchemaMB,
    CertificateRevocationSchemaMB,
    CertificateVerificationResponseSchemaMB,
)
from app_resource.schemas.enrollment import (
    EnrollmentResponseSchemaMB,
)
from app_resource.services.certificate_service import (
    CertificateServiceMB,
)

router = APIRouter(
    tags=["Certificates"],
)

@router.post(
    "/courses/{course_id}/complete",
    response_model=EnrollmentResponseSchemaMB,
)
def complete_student_course_endpointMB(
    course_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = CertificateServiceMB(db)

    return service.complete_student_courseMB(
        course_id=course_id,
        student_id=current_user.id,
    )

@router.post(
    "/courses/{course_id}/certificates",
    response_model=CertificateResponseSchemaMB,
)
def issue_course_certificate_endpointMB(
    course_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = CertificateServiceMB(db)

    return service.issue_course_certificateMB(
        course_id=course_id,
        student_id=current_user.id,
    )

@router.get(
    "/certificates/me",
    response_model=list[CertificateResponseSchemaMB],
)
def get_my_certificates_endpointMB(
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = CertificateServiceMB(db)

    return service.get_student_certificatesMB(
        student_id=current_user.id,
    )

@router.get(
    "/certificates/verify/{verification_code}",
    response_model=CertificateVerificationResponseSchemaMB,
)
def verify_certificate_endpointMB(
    verification_code: str,
    db: Session = Depends(get_db_sessionMB),
):

    service = CertificateServiceMB(db)

    return service.verify_certificateMB(
        verification_code=verification_code,
    )

@router.get(
    "/certificates/{certificate_id}",
    response_model=CertificateResponseSchemaMB,
)
def get_certificate_details_endpointMB(
    certificate_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = CertificateServiceMB(db)

    return service.get_certificate_detailsMB(
        certificate_id=certificate_id,
        requesting_user_id=current_user.id,
    )

@router.post(
    "/certificates/{certificate_id}/revoke",
    response_model=CertificateResponseSchemaMB,
)
def revoke_certificate_endpointMB(
    certificate_id: int,
    revocation_data: CertificateRevocationSchemaMB | None = None,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = CertificateServiceMB(db)

    return service.revoke_certificateMB(
        certificate_id=certificate_id,
        requesting_user_id=current_user.id,
        revocation_data=revocation_data,
    )