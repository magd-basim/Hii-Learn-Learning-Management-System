from sqlalchemy.orm import configure_mappers

import app_resource.models

from app_resource.models.course import CourseModelMB
from app_resource.models.course_content import (
    CourseSectionModelMB,
    LessonModelMB,
    LessonMaterialModelMB,
)

def test_course_free_price_constraint_existsMB():

    constraint_names = {
        constraint.name
        for constraint in CourseModelMB.__table__.constraints
    }

    assert "ck_courses_free_price_consistency" in constraint_names

def test_course_created_at_index_existsMB():

    index_names = {
        index.name
        for index in CourseModelMB.__table__.indexes
    }

    assert "ix_courses_created_at" in index_names

def test_course_and_content_relationships_are_registeredMB():

    configure_mappers()

    assert (
        CourseModelMB.__mapper__.relationships["sections"].back_populates
        == "course"
    )

    assert (
        CourseSectionModelMB.__mapper__.relationships["course"].back_populates
        == "sections"
    )

    assert (
        CourseSectionModelMB.__mapper__.relationships["lessons"].back_populates
        == "section"
    )

    assert (
        LessonModelMB.__mapper__.relationships["section"].back_populates
        == "lessons"
    )

    assert (
        LessonModelMB.__mapper__.relationships["materials"].back_populates
        == "lesson"
    )

    assert (
        LessonMaterialModelMB.__mapper__.relationships["lesson"].back_populates
        == "materials"
    )