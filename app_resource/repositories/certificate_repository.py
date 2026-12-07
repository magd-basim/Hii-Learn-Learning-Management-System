from sqlalchemy import select
from sqlalchemy.orm import Session

from app_resource.models.certificate import CertificateModelMB

class CertificateRepositoryMB:

    def __init__(self, db: Session):

        self.db = db

    def create_certificateMB(
        self,
        certificate_data: dict,
    ):

        certificate = CertificateModelMB(
            **certificate_data
        )

        self.db.add(certificate)
        self.db.flush()
        self.db.refresh(certificate)

        return certificate

    def get_certificate_by_idMB(
        self,
        certificate_id: int,
    ):

        statement = select(
            CertificateModelMB
        ).where(
            CertificateModelMB.id == certificate_id
        )

        return self.db.scalar(statement)

    def get_certificate_by_numberMB(
        self,
        certificate_number: str,
    ):

        statement = select(
            CertificateModelMB
        ).where(
            CertificateModelMB.certificate_number == certificate_number
        )

        return self.db.scalar(statement)

    def get_certificate_by_verification_codeMB(
        self,
        verification_code: str,
    ):

        statement = select(
            CertificateModelMB
        ).where(
            CertificateModelMB.verification_code == verification_code
        )

        return self.db.scalar(statement)

    def get_student_course_certificateMB(
        self,
        student_id: int,
        course_id: int,
    ):

        statement = select(
            CertificateModelMB
        ).where(
            CertificateModelMB.student_id == student_id,
            CertificateModelMB.course_id == course_id,
        )

        return self.db.scalar(statement)

    def get_student_certificatesMB(
        self,
        student_id: int,
    ):

        statement = (
            select(CertificateModelMB)
            .where(
                CertificateModelMB.student_id == student_id
            )
            .order_by(
                CertificateModelMB.issued_at.desc(),
                CertificateModelMB.id.desc(),
            )
        )

        return list(
            self.db.scalars(statement).all()
        )

    def get_course_certificatesMB(
        self,
        course_id: int,
    ):

        statement = (
            select(CertificateModelMB)
            .where(
                CertificateModelMB.course_id == course_id
            )
            .order_by(
                CertificateModelMB.issued_at.desc(),
                CertificateModelMB.id.desc(),
            )
        )

        return list(
            self.db.scalars(statement).all()
        )

    def update_certificate_statusMB(
        self,
        certificate: CertificateModelMB,
        update_data: dict,
    ):

        for field, value in update_data.items():

            setattr(
                certificate,
                field,
                value,
            )

        self.db.flush()
        self.db.refresh(certificate)

        return certificate