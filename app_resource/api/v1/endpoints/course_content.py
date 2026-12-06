
from fastapi import (
    APIRouter,
    Depends,
    Response,
    status,
)
from sqlalchemy.orm import Session

from app_resource.api.dependencies import (
    get_current_authenticated_userMB,
    get_db_sessionMB,
    require_permissionMB,
)
from app_resource.models.user import UserModelMB
from app_resource.schemas.course_content import (
    ContentReorderSchemaMB,
    CourseSectionCreateSchemaMB,
    CourseSectionResponseSchemaMB,
    CourseSectionUpdateSchemaMB,
    LessonCreateSchemaMB,
    LessonMaterialCreateSchemaMB,
    LessonMaterialResponseSchemaMB,
    LessonResponseSchemaMB,
    LessonUpdateSchemaMB,
)
from app_resource.services.course_content_service import (
    CourseSectionServiceMB,
    LessonMaterialServiceMB,
    LessonServiceMB,
)


router = APIRouter(
    tags=["Course Content"],
)


# Course Sections


@router.post(
    "/courses/{course_id}/sections",
    response_model=CourseSectionResponseSchemaMB,
    status_code=status.HTTP_201_CREATED,
)
def create_course_section_endpointMB(
    course_id: int,
    section_data: CourseSectionCreateSchemaMB,
    current_user: UserModelMB = Depends(
        require_permissionMB(
            "course.update",
            scope_type="course",
            scope_id_param="course_id",
        )
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = CourseSectionServiceMB(db)

    return service.create_course_sectionMB(
        course_id=course_id,
        section_data=section_data,
        user_id=current_user.id,
    )


@router.get(
    "/courses/{course_id}/sections",
    response_model=list[CourseSectionResponseSchemaMB],
)
def get_course_sections_endpointMB(
    course_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = CourseSectionServiceMB(db)

    return service.get_course_sectionsMB(
        course_id=course_id,
        user_id=current_user.id,
    )


@router.put(
    "/sections/{section_id}",
    response_model=CourseSectionResponseSchemaMB,
)
def update_course_section_endpointMB(
    section_id: int,
    update_data: CourseSectionUpdateSchemaMB,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = CourseSectionServiceMB(db)

    return service.update_course_sectionMB(
        section_id=section_id,
        update_data=update_data,
        user_id=current_user.id,
    )


@router.delete(
    "/sections/{section_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_course_section_endpointMB(
    section_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = CourseSectionServiceMB(db)

    service.delete_course_sectionMB(
        section_id=section_id,
        user_id=current_user.id,
    )

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.patch(
    "/courses/{course_id}/sections/reorder",
    response_model=list[CourseSectionResponseSchemaMB],
)
def reorder_course_sections_endpointMB(
    course_id: int,
    reorder_data: ContentReorderSchemaMB,
    current_user: UserModelMB = Depends(
        require_permissionMB(
            "course.update",
            scope_type="course",
            scope_id_param="course_id",
        )
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = CourseSectionServiceMB(db)

    return service.reorder_course_sectionsMB(
        course_id=course_id,
        reorder_data=reorder_data,
        user_id=current_user.id,
    )


# Course Publication


@router.post(
    "/courses/{course_id}/publish",
    response_model=dict,
)
def publish_course_endpointMB(
    course_id: int,
    current_user: UserModelMB = Depends(
        require_permissionMB(
            "course.publish",
            scope_type="course",
            scope_id_param="course_id",
        )
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = CourseSectionServiceMB(db)

    course = service.publish_courseMB(
        course_id=course_id,
        user_id=current_user.id,
    )

    return {
        "message": "Course published successfully",
        "course_id": course.id,
        "status": course.status,
        "published_at": course.published_at,
    }


@router.post(
    "/courses/{course_id}/unpublish",
    response_model=dict,
)
def unpublish_course_endpointMB(
    course_id: int,
    current_user: UserModelMB = Depends(
        require_permissionMB(
            "course.publish",
            scope_type="course",
            scope_id_param="course_id",
        )
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = CourseSectionServiceMB(db)

    course = service.unpublish_courseMB(
        course_id=course_id,
        user_id=current_user.id,
    )

    return {
        "message": "Course unpublished successfully",
        "course_id": course.id,
        "status": course.status,
    }


# Lessons


@router.post(
    "/sections/{section_id}/lessons",
    response_model=LessonResponseSchemaMB,
    status_code=status.HTTP_201_CREATED,
)
def create_lesson_endpointMB(
    section_id: int,
    lesson_data: LessonCreateSchemaMB,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = LessonServiceMB(db)

    return service.create_lessonMB(
        section_id=section_id,
        lesson_data=lesson_data,
        user_id=current_user.id,
    )


@router.get(
    "/sections/{section_id}/lessons",
    response_model=list[LessonResponseSchemaMB],
)
def get_section_lessons_endpointMB(
    section_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = LessonServiceMB(db)

    return service.get_section_lessonsMB(
        section_id=section_id,
        user_id=current_user.id,
    )


@router.get(
    "/lessons/{lesson_id}",
    response_model=LessonResponseSchemaMB,
)
def get_lesson_details_endpointMB(
    lesson_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = LessonServiceMB(db)

    return service.get_lesson_detailsMB(
        lesson_id=lesson_id,
        user_id=current_user.id,
    )


@router.get(
    "/lessons/{lesson_id}/preview",
    response_model=LessonResponseSchemaMB,
)
def get_public_lesson_preview_endpointMB(
    lesson_id: int,
    db: Session = Depends(get_db_sessionMB),
):

    service = LessonServiceMB(db)

    return service.get_lesson_detailsMB(
        lesson_id=lesson_id,
        user_id=None,
    )


@router.put(
    "/lessons/{lesson_id}",
    response_model=LessonResponseSchemaMB,
)
def update_lesson_endpointMB(
    lesson_id: int,
    update_data: LessonUpdateSchemaMB,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = LessonServiceMB(db)

    return service.update_lessonMB(
        lesson_id=lesson_id,
        update_data=update_data,
        user_id=current_user.id,
    )


@router.delete(
    "/lessons/{lesson_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_lesson_endpointMB(
    lesson_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = LessonServiceMB(db)

    service.delete_lessonMB(
        lesson_id=lesson_id,
        user_id=current_user.id,
    )

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/lessons/{lesson_id}/publish",
    response_model=LessonResponseSchemaMB,
)
def publish_lesson_endpointMB(
    lesson_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = LessonServiceMB(db)

    return service.publish_lessonMB(
        lesson_id=lesson_id,
        user_id=current_user.id,
    )


@router.post(
    "/lessons/{lesson_id}/unpublish",
    response_model=LessonResponseSchemaMB,
)
def unpublish_lesson_endpointMB(
    lesson_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = LessonServiceMB(db)

    return service.unpublish_lessonMB(
        lesson_id=lesson_id,
        user_id=current_user.id,
    )


@router.patch(
    "/sections/{section_id}/lessons/reorder",
    response_model=list[LessonResponseSchemaMB],
)
def reorder_lessons_endpointMB(
    section_id: int,
    reorder_data: ContentReorderSchemaMB,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = LessonServiceMB(db)

    return service.reorder_lessonsMB(
        section_id=section_id,
        reorder_data=reorder_data,
        user_id=current_user.id,
    )


# Lesson Materials


@router.post(
    "/lessons/{lesson_id}/materials",
    response_model=LessonMaterialResponseSchemaMB,
    status_code=status.HTTP_201_CREATED,
)
def add_lesson_material_endpointMB(
    lesson_id: int,
    material_data: LessonMaterialCreateSchemaMB,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = LessonMaterialServiceMB(db)

    return service.add_lesson_materialMB(
        lesson_id=lesson_id,
        material_data=material_data,
        user_id=current_user.id,
    )


@router.get(
    "/lessons/{lesson_id}/materials",
    response_model=list[LessonMaterialResponseSchemaMB],
)
def get_lesson_materials_endpointMB(
    lesson_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = LessonMaterialServiceMB(db)

    return service.get_lesson_materialsMB(
        lesson_id=lesson_id,
        user_id=current_user.id,
    )


@router.delete(
    "/lesson-materials/{material_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_lesson_material_endpointMB(
    material_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = LessonMaterialServiceMB(db)

    service.delete_lesson_materialMB(
        material_id=material_id,
        user_id=current_user.id,
    )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
