from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app_resource.models.external_account import (
    ExternalAccountModelMB,
)


class ExternalAccountRepositoryMB:

    def __init__(self, db: Session):

        self.db = db

    def create_external_accountMB(
        self,
        user_id: int,
        provider: str,
        provider_user_id: str,
        provider_email: str,
    ):

        account = ExternalAccountModelMB(
            user_id=user_id,
            provider=provider,
            provider_user_id=provider_user_id,
            provider_email=provider_email,
        )

        self.db.add(account)
        self.db.flush()
        self.db.refresh(account)

        return account

    def get_external_accountMB(
        self,
        provider: str,
        provider_user_id: str,
    ):

        statement = select(
            ExternalAccountModelMB
        ).where(
            ExternalAccountModelMB.provider == provider,
            ExternalAccountModelMB.provider_user_id == provider_user_id,
        )

        return self.db.scalar(statement)

    def get_external_account_by_idMB(
        self,
        account_id: int,
    ):

        statement = select(
            ExternalAccountModelMB
        ).where(
            ExternalAccountModelMB.id == account_id
        )

        return self.db.scalar(statement)

    def get_user_external_accountsMB(
        self,
        user_id: int,
    ):

        statement = select(
            ExternalAccountModelMB
        ).where(
            ExternalAccountModelMB.user_id == user_id
        )

        return list(self.db.scalars(statement).all())

    def count_user_external_accountsMB(
        self,
        user_id: int,
    ):

        statement = select(
            func.count(ExternalAccountModelMB.id)
        ).where(
            ExternalAccountModelMB.user_id == user_id
        )

        return self.db.scalar(statement) or 0

    def delete_external_accountMB(
        self,
        account,
    ):

        self.db.delete(account)
        self.db.flush()