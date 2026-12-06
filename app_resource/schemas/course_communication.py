
from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)


class AnnouncementCreateSchemaMB(BaseModel):

    title: str = Field(
        min_length=3,
        max_length=200,
    )

    content: str = Field(
        min_length=5,
        max_length=20000,
    )

    @model_validator(mode="after")
    def validate_announcement_textMB(self):

        self.title = self.title.strip()
        self.content = self.content.strip()

        if not self.title or not self.content:
            raise ValueError(
                "Announcement title and content are required"
            )

        return self


class AnnouncementUpdateSchemaMB(BaseModel):

    title: str | None = Field(
        default=None,
        min_length=3,
        max_length=200,
    )

    content: str | None = Field(
        default=None,
        min_length=5,
        max_length=20000,
    )

    @model_validator(mode="after")
    def validate_announcement_updateMB(self):

        if self.title is not None:
            self.title = self.title.strip()

            if not self.title:
                raise ValueError(
                    "Announcement title cannot be empty"
                )

        if self.content is not None:
            self.content = self.content.strip()

            if not self.content:
                raise ValueError(
                    "Announcement content cannot be empty"
                )

        return self


class AnnouncementResponseSchemaMB(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    course_id: int
    created_by: int
    title: str
    content: str
    is_published: bool
    published_at: datetime | None
    created_at: datetime
    updated_at: datetime


class AnnouncementListResponseSchemaMB(BaseModel):

    items: list[AnnouncementResponseSchemaMB]
    total: int
    page: int
    page_size: int
    pages: int


class DiscussionThreadCreateSchemaMB(BaseModel):

    lesson_id: int | None = Field(
        default=None,
        gt=0,
    )

    title: str = Field(
        min_length=3,
        max_length=200,
    )

    content: str = Field(
        min_length=5,
        max_length=20000,
    )

    @model_validator(mode="after")
    def validate_thread_textMB(self):

        self.title = self.title.strip()
        self.content = self.content.strip()

        if not self.title or not self.content:
            raise ValueError(
                "Discussion title and content are required"
            )

        return self


class DiscussionThreadUpdateSchemaMB(BaseModel):

    title: str | None = Field(
        default=None,
        min_length=3,
        max_length=200,
    )

    content: str | None = Field(
        default=None,
        min_length=5,
        max_length=20000,
    )

    @model_validator(mode="after")
    def validate_thread_updateMB(self):

        if self.title is not None:
            self.title = self.title.strip()

            if not self.title:
                raise ValueError(
                    "Discussion title cannot be empty"
                )

        if self.content is not None:
            self.content = self.content.strip()

            if not self.content:
                raise ValueError(
                    "Discussion content cannot be empty"
                )

        return self


class DiscussionThreadResponseSchemaMB(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    course_id: int
    lesson_id: int | None
    created_by: int
    title: str
    content: str
    status: str
    created_at: datetime
    updated_at: datetime


class DiscussionThreadListResponseSchemaMB(BaseModel):

    items: list[DiscussionThreadResponseSchemaMB]
    total: int
    page: int
    page_size: int
    pages: int


class DiscussionReplyCreateSchemaMB(BaseModel):

    content: str = Field(
        min_length=1,
        max_length=10000,
    )

    parent_reply_id: int | None = Field(
        default=None,
        gt=0,
    )

    @model_validator(mode="after")
    def validate_reply_contentMB(self):

        self.content = self.content.strip()

        if not self.content:
            raise ValueError(
                "Reply content cannot be empty"
            )

        return self


class DiscussionReplyUpdateSchemaMB(BaseModel):

    content: str = Field(
        min_length=1,
        max_length=10000,
    )

    @model_validator(mode="after")
    def validate_reply_updateMB(self):

        self.content = self.content.strip()

        if not self.content:
            raise ValueError(
                "Reply content cannot be empty"
            )

        return self


class DiscussionReplyResponseSchemaMB(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    thread_id: int
    created_by: int
    content: str
    parent_reply_id: int | None
    created_at: datetime
    updated_at: datetime


class DiscussionReplyListResponseSchemaMB(BaseModel):

    items: list[DiscussionReplyResponseSchemaMB]
    total: int
    page: int
    page_size: int
    pages: int
