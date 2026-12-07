from datetime import datetime, timezone

from app_resource.repositories.certificate_repository import (
    CertificateRepositoryMB,
)
from app_resource.services.certificate_service import (
    CertificateServiceMB,
)

def test_certificate_pdf_generationMB():

    service = CertificateServiceMB.__new__(
        CertificateServiceMB
    )

    pdf_content = service.generate_certificate_pdfMB(
        student_name="Test Student",
        course_title="Python Backend",
        certificate_number="HII-2026-TEST123",
        verification_code="test-verification-code",
        issued_at=datetime.now(timezone.utc),
    )

    assert pdf_content.startswith(b"%PDF")
    assert len(pdf_content) > 500

def test_get_student_course_certificate_returns_noneMB(
    db_session,
):

    repository = CertificateRepositoryMB(
        db_session
    )

    certificate = repository.get_student_course_certificateMB(
        student_id=999999,
        course_id=999999,
    )

    assert certificate is None