
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app_resource.models.course_communication import (
    AnnouncementModelMB,
    DiscussionReplyModelMB,
    DiscussionThreadModelMB,
)


class AnnouncementRepositoryMB:

    def __init__(self, db: Session):
        self.db = db

    def create_announcementMB(self, announcement_data: dict):

        announcement = AnnouncementModelMB(**announcement_data)

        self.db.add(announcement)
        self.db.flush()
        self.db.refresh(announcement)

        return announcement

    def get_announcement_by_idMB(self, announcement_id: int):

        statement = select(
            AnnouncementModelMB
        ).where(
            AnnouncementModelMB.id == announcement_id
        )

        return self.db.scalar(statement)

    def get_course_announcementsMB(
        self,
        course_id: int,
        page: int = 1,
        page_size: int = 20,
        published_only: bool = False,
    ):

        statement = select(
            AnnouncementModelMB
        ).where(
            AnnouncementModelMB.course_id == course_id
        )

        count_statement = select(
            func.count(AnnouncementModelMB.id)
        ).where(
            AnnouncementModelMB.course_id == course_id
        )

        if published_only:

            statement = statement.where(
                AnnouncementModelMB.is_published.is_(True)
            )

            count_statement = count_statement.where(
                AnnouncementModelMB.is_published.is_(True)
            )

        total = self.db.scalar(count_statement) or 0

        statement = statement.order_by(
            AnnouncementModelMB.published_at.desc().nullslast(),
            AnnouncementModelMB.created_at.desc(),
            AnnouncementModelMB.id.desc(),
        ).offset(
            (page - 1) * page_size
        ).limit(page_size)

        items = list(self.db.scalars(statement).all())

        return items, total

    def update_announcementMB(
        self,
        announcement: AnnouncementModelMB,
        update_data: dict,
    ):

        for field, value in update_data.items():
            setattr(announcement, field, value)

        self.db.flush()
        self.db.refresh(announcement)

        return announcement

    def delete_announcementMB(
        self,
        announcement: AnnouncementModelMB,
    ):

        self.db.delete(announcement)
        self.db.flush()

    def publish_announcementMB(
        self,
        announcement: AnnouncementModelMB,
        published_at,
    ):

        announcement.is_published = True
        announcement.published_at = published_at

        self.db.flush()
        self.db.refresh(announcement)

        return announcement


class DiscussionRepositoryMB:

    def __init__(self, db: Session):
        self.db = db

    def create_discussion_threadMB(self, thread_data: dict):

        thread = DiscussionThreadModelMB(**thread_data)

        self.db.add(thread)
        self.db.flush()
        self.db.refresh(thread)

        return thread

    def get_thread_by_idMB(self, thread_id: int):

        statement = select(
            DiscussionThreadModelMB
        ).where(
            DiscussionThreadModelMB.id == thread_id
        )

        return self.db.scalar(statement)

    def get_course_discussion_threadsMB(
        self,
        course_id: int,
        page: int = 1,
        page_size: int = 20,
        open_only: bool = False,
    ):

        statement = select(
            DiscussionThreadModelMB
        ).where(
            DiscussionThreadModelMB.course_id == course_id
        )

        count_statement = select(
            func.count(DiscussionThreadModelMB.id)
        ).where(
            DiscussionThreadModelMB.course_id == course_id
        )

        if open_only:

            statement = statement.where(
                DiscussionThreadModelMB.status == "open"
            )

            count_statement = count_statement.where(
                DiscussionThreadModelMB.status == "open"
            )

        total = self.db.scalar(count_statement) or 0

        statement = statement.order_by(
            DiscussionThreadModelMB.created_at.desc(),
            DiscussionThreadModelMB.id.desc(),
        ).offset(
            (page - 1) * page_size
        ).limit(page_size)

        items = list(self.db.scalars(statement).all())

        return items, total

    def update_discussion_threadMB(
        self,
        thread: DiscussionThreadModelMB,
        update_data: dict,
    ):

        for field, value in update_data.items():
            setattr(thread, field, value)

        self.db.flush()
        self.db.refresh(thread)

        return thread

    def close_discussion_threadMB(
        self,
        thread: DiscussionThreadModelMB,
    ):

        thread.status = "closed"

        self.db.flush()
        self.db.refresh(thread)

        return thread

    def delete_discussion_threadMB(
        self,
        thread: DiscussionThreadModelMB,
    ):

        self.db.delete(thread)
        self.db.flush()

    def create_discussion_replyMB(self, reply_data: dict):

        reply = DiscussionReplyModelMB(**reply_data)

        self.db.add(reply)
        self.db.flush()
        self.db.refresh(reply)

        return reply

    def get_discussion_reply_by_idMB(self, reply_id: int):

        statement = select(
            DiscussionReplyModelMB
        ).where(
            DiscussionReplyModelMB.id == reply_id
        )

        return self.db.scalar(statement)

    def get_thread_repliesMB(
        self,
        thread_id: int,
        page: int = 1,
        page_size: int = 50,
    ):

        statement = select(
            DiscussionReplyModelMB
        ).where(
            DiscussionReplyModelMB.thread_id == thread_id
        )

        count_statement = select(
            func.count(DiscussionReplyModelMB.id)
        ).where(
            DiscussionReplyModelMB.thread_id == thread_id
        )

        total = self.db.scalar(count_statement) or 0

        statement = statement.order_by(
            DiscussionReplyModelMB.created_at.asc(),
            DiscussionReplyModelMB.id.asc(),
        ).offset(
            (page - 1) * page_size
        ).limit(page_size)

        items = list(self.db.scalars(statement).all())

        return items, total

    def update_discussion_replyMB(
        self,
        reply: DiscussionReplyModelMB,
        update_data: dict,
    ):

        for field, value in update_data.items():
            setattr(reply, field, value)

        self.db.flush()
        self.db.refresh(reply)

        return reply

    def delete_discussion_replyMB(
        self,
        reply: DiscussionReplyModelMB,
    ):

        self.db.delete(reply)
        self.db.flush()
