
from datetime import datetime

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app_resource.models.notification import NotificationModelMB


class NotificationRepositoryMB:

    def __init__(self, db: Session):
        self.db = db

    def create_notificationMB(
        self,
        notification_data: dict,
    ):

        notification = NotificationModelMB(
            **notification_data
        )

        self.db.add(notification)
        self.db.flush()
        self.db.refresh(notification)

        return notification

    def get_notification_by_idMB(
        self,
        notification_id: int,
    ):

        statement = select(
            NotificationModelMB
        ).where(
            NotificationModelMB.id == notification_id
        )

        return self.db.scalar(statement)

    def get_notification_by_event_keyMB(
        self,
        user_id: int,
        event_key: str,
    ):

        statement = select(
            NotificationModelMB
        ).where(
            NotificationModelMB.user_id == user_id,
            NotificationModelMB.event_key == event_key,
        )

        return self.db.scalar(statement)

    def get_user_notificationsMB(
        self,
        user_id: int,
        page: int = 1,
        page_size: int = 20,
        unread_only: bool = False,
    ):

        statement = select(
            NotificationModelMB
        ).where(
            NotificationModelMB.user_id == user_id
        )

        count_statement = select(
            func.count(NotificationModelMB.id)
        ).where(
            NotificationModelMB.user_id == user_id
        )

        if unread_only:

            statement = statement.where(
                NotificationModelMB.is_read.is_(False)
            )

            count_statement = count_statement.where(
                NotificationModelMB.is_read.is_(False)
            )

        total = self.db.scalar(count_statement) or 0

        statement = statement.order_by(
            NotificationModelMB.created_at.desc(),
            NotificationModelMB.id.desc(),
        ).offset(
            (page - 1) * page_size
        ).limit(page_size)

        items = list(self.db.scalars(statement).all())

        return items, total

    def count_unread_notificationsMB(
        self,
        user_id: int,
    ) -> int:

        statement = select(
            func.count(NotificationModelMB.id)
        ).where(
            NotificationModelMB.user_id == user_id,
            NotificationModelMB.is_read.is_(False),
        )

        return self.db.scalar(statement) or 0

    def mark_notification_as_readMB(
        self,
        notification: NotificationModelMB,
        read_at: datetime,
    ):

        notification.is_read = True
        notification.read_at = read_at

        self.db.flush()
        self.db.refresh(notification)

        return notification

    def mark_all_notifications_as_readMB(
        self,
        user_id: int,
        read_at: datetime,
    ):

        statement = (
            update(NotificationModelMB)
            .where(
                NotificationModelMB.user_id == user_id,
                NotificationModelMB.is_read.is_(False),
            )
            .values(
                is_read=True,
                read_at=read_at,
            )
        )

        result = self.db.execute(statement)

        return result.rowcount or 0

    def delete_notificationMB(
        self,
        notification: NotificationModelMB,
    ):

        self.db.delete(notification)
        self.db.flush()
