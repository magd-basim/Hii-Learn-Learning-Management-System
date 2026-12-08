from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app_resource.api.dependencies import get_db_sessionMB
from app_resource.schemas.course_content import (
    CourseSectionResponseSchemaMB,
    LessonResponseSchemaMB,
)
from app_resource.services.course_content_service import (
    CourseSectionServiceMB,
    LessonServiceMB,
)


router = APIRouter(
    prefix="/public",
    tags=["Public Course Content"],
)


@router.get(
    "/courses/{course_id}/sections",
    response_model=list[CourseSectionResponseSchemaMB],
)
def get_public_course_sections_endpointMB(
    course_id: int,
    db: Session = Depends(get_db_sessionMB),
):
    service = CourseSectionServiceMB(db)

    return service.get_course_sectionsMB(
        course_id=course_id,
        user_id=None,
    )


@router.get(
    "/sections/{section_id}/lessons",
    response_model=list[LessonResponseSchemaMB],
)
def get_public_section_lessons_endpointMB(
    section_id: int,
    db: Session = Depends(get_db_sessionMB),
):
    service = LessonServiceMB(db)

    return service.get_section_lessonsMB(
        section_id=section_id,
        user_id=None,
    )
