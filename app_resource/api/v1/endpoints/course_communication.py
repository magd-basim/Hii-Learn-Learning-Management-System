
from fastapi import (
    APIRouter,
    Depends,
    Query,
    Response,
    status,
)
from sqlalchemy.orm import Session

from app_resource.api.dependencies import (
    get_current_authenticated_userMB,
    get_db_sessionMB,
)
from app_resource.models.user import UserModelMB
from app_resource.schemas.course_communication import (
    AnnouncementCreateSchemaMB,
    AnnouncementListResponseSchemaMB,
    AnnouncementResponseSchemaMB,
    AnnouncementUpdateSchemaMB,
    DiscussionReplyCreateSchemaMB,
    DiscussionReplyListResponseSchemaMB,
    DiscussionReplyResponseSchemaMB,
    DiscussionReplyUpdateSchemaMB,
    DiscussionThreadCreateSchemaMB,
    DiscussionThreadListResponseSchemaMB,
    DiscussionThreadResponseSchemaMB,
    DiscussionThreadUpdateSchemaMB,
)
from app_resource.services.course_communication_service import (
    AnnouncementServiceMB,
    DiscussionServiceMB,
)


router = APIRouter(
    tags=["Course Communication"],
)


# Course Announcements


@router.post(
    "/courses/{course_id}/announcements",
    response_model=AnnouncementResponseSchemaMB,
    status_code=status.HTTP_201_CREATED,
)
def create_course_announcement_endpointMB(
    course_id: int,
    announcement_data: AnnouncementCreateSchemaMB,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = AnnouncementServiceMB(db)

    return service.create_course_announcementMB(
        course_id=course_id,
        announcement_data=announcement_data,
        created_by=current_user.id,
    )


@router.get(
    "/courses/{course_id}/announcements",
    response_model=AnnouncementListResponseSchemaMB,
)
def get_course_announcements_endpointMB(
    course_id: int,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = AnnouncementServiceMB(db)

    return service.get_course_announcementsMB(
        course_id=course_id,
        requesting_user_id=current_user.id,
        page=page,
        page_size=page_size,
    )


@router.put(
    "/announcements/{announcement_id}",
    response_model=AnnouncementResponseSchemaMB,
)
def update_course_announcement_endpointMB(
    announcement_id: int,
    update_data: AnnouncementUpdateSchemaMB,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = AnnouncementServiceMB(db)

    return service.update_course_announcementMB(
        announcement_id=announcement_id,
        update_data=update_data,
        requesting_user_id=current_user.id,
    )


@router.delete(
    "/announcements/{announcement_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_course_announcement_endpointMB(
    announcement_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = AnnouncementServiceMB(db)

    service.delete_course_announcementMB(
        announcement_id=announcement_id,
        requesting_user_id=current_user.id,
    )

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )


@router.post(
    "/announcements/{announcement_id}/publish",
    response_model=AnnouncementResponseSchemaMB,
)
def publish_course_announcement_endpointMB(
    announcement_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = AnnouncementServiceMB(db)

    return service.publish_course_announcementMB(
        announcement_id=announcement_id,
        requesting_user_id=current_user.id,
    )


# Course Discussions


@router.post(
    "/courses/{course_id}/discussions",
    response_model=DiscussionThreadResponseSchemaMB,
    status_code=status.HTTP_201_CREATED,
)
def create_discussion_thread_endpointMB(
    course_id: int,
    thread_data: DiscussionThreadCreateSchemaMB,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = DiscussionServiceMB(db)

    return service.create_discussion_threadMB(
        course_id=course_id,
        thread_data=thread_data,
        created_by=current_user.id,
    )


@router.get(
    "/courses/{course_id}/discussions",
    response_model=DiscussionThreadListResponseSchemaMB,
)
def get_course_discussions_endpointMB(
    course_id: int,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = DiscussionServiceMB(db)

    return service.get_course_discussionsMB(
        course_id=course_id,
        requesting_user_id=current_user.id,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/discussions/{thread_id}",
)
def get_discussion_thread_details_endpointMB(
    thread_id: int,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=100),
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = DiscussionServiceMB(db)

    return service.get_discussion_thread_detailsMB(
        thread_id=thread_id,
        requesting_user_id=current_user.id,
        page=page,
        page_size=page_size,
    )


@router.put(
    "/discussions/{thread_id}",
    response_model=DiscussionThreadResponseSchemaMB,
)
def update_discussion_thread_endpointMB(
    thread_id: int,
    update_data: DiscussionThreadUpdateSchemaMB,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = DiscussionServiceMB(db)

    return service.update_discussion_threadMB(
        thread_id=thread_id,
        update_data=update_data,
        requesting_user_id=current_user.id,
    )


@router.post(
    "/discussions/{thread_id}/close",
    response_model=DiscussionThreadResponseSchemaMB,
)
def close_discussion_thread_endpointMB(
    thread_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = DiscussionServiceMB(db)

    return service.close_discussion_threadMB(
        thread_id=thread_id,
        requesting_user_id=current_user.id,
    )


@router.delete(
    "/discussions/{thread_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_discussion_thread_endpointMB(
    thread_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = DiscussionServiceMB(db)

    service.delete_discussion_threadMB(
        thread_id=thread_id,
        requesting_user_id=current_user.id,
    )

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )


# Discussion Replies


@router.post(
    "/discussions/{thread_id}/replies",
    response_model=DiscussionReplyResponseSchemaMB,
    status_code=status.HTTP_201_CREATED,
)
def create_discussion_reply_endpointMB(
    thread_id: int,
    reply_data: DiscussionReplyCreateSchemaMB,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = DiscussionServiceMB(db)

    return service.create_discussion_replyMB(
        thread_id=thread_id,
        reply_data=reply_data,
        created_by=current_user.id,
    )


@router.put(
    "/discussion-replies/{reply_id}",
    response_model=DiscussionReplyResponseSchemaMB,
)
def update_discussion_reply_endpointMB(
    reply_id: int,
    update_data: DiscussionReplyUpdateSchemaMB,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = DiscussionServiceMB(db)

    return service.update_discussion_replyMB(
        reply_id=reply_id,
        update_data=update_data,
        requesting_user_id=current_user.id,
    )


@router.delete(
    "/discussion-replies/{reply_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_discussion_reply_endpointMB(
    reply_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = DiscussionServiceMB(db)

    service.delete_discussion_replyMB(
        reply_id=reply_id,
        requesting_user_id=current_user.id,
    )

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )
