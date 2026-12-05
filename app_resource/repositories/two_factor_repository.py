
from sqlalchemy import select, delete
from sqlalchemy.orm import Session

from app_resource.models.two_factor_auth import TwoFactorAuthModelMB
from app_resource.models.recovery_code import RecoveryCodeModelMB


class TwoFactorRepositoryMB:

    def __init__(self, db: Session):
        self.db = db

    def get_user_two_factorMB(
      self,
       user_id: int,
       lock: bool = False,
       ):

        statement = select(TwoFactorAuthModelMB).where(
           TwoFactorAuthModelMB.user_id == user_id
    )

        if lock:
          statement = statement.with_for_update()

        return self.db.scalar(statement)

    def create_two_factorMB(
        self,
        user_id: int,
        method: str,
        secret_encrypted: str | None = None,
    ):

        record = TwoFactorAuthModelMB(
            user_id=user_id,
            method=method,
            secret_encrypted=secret_encrypted,
            is_enabled=False,
        )

        self.db.add(record)
        self.db.flush()
        self.db.refresh(record)

        return record

    def update_two_factorMB(
        self,
        record,
        update_data: dict,
    ):

        for field, value in update_data.items():
            setattr(record, field, value)

        self.db.flush()
        self.db.refresh(record)

        return record

    def delete_two_factorMB(self, record):

        self.db.delete(record)
        self.db.flush()

    def delete_user_recovery_codesMB(self, user_id: int):

        statement = delete(RecoveryCodeModelMB).where(
            RecoveryCodeModelMB.user_id == user_id
        )

        self.db.execute(statement)

    def create_recovery_codesMB(
        self,
        user_id: int,
        code_hashes: list[str],
    ):

        records = [
            RecoveryCodeModelMB(
                user_id=user_id,
                code_hash=code_hash,
            )
            for code_hash in code_hashes
        ]

        self.db.add_all(records)
        self.db.flush()

        return records

    def get_recovery_codeMB(
        self,
        user_id: int,
        code_hash: str,
    ):

        statement = (
            select(RecoveryCodeModelMB)
            .where(
                RecoveryCodeModelMB.user_id == user_id,
                RecoveryCodeModelMB.code_hash == code_hash,
                RecoveryCodeModelMB.used_at.is_(None),
            )
            .with_for_update()
        )

        return self.db.scalar(statement)

    def mark_recovery_code_as_usedMB(self, record):

        from datetime import datetime, timezone

        record.used_at = datetime.now(timezone.utc)

        self.db.flush()

        return record
