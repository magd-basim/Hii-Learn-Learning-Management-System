
from sqlalchemy import select

from app_resource.models.course import CourseModelMB
from app_resource.models.course_content import (
    CourseSectionModelMB,
    LessonModelMB,
)

from app_resource.seeds.context import SeedContextMB
from app_resource.seeds.helpers import get_or_createMB


COURSE_CONTENT_MB = {
    "python-backend-development": [
        {
            "title": "Getting Started with Python",
            "description": "Python fundamentals and development setup.",
            "lessons": [
                {
                    "title": "Introduction to Python",
                    "description": "An overview of Python and its use cases.",
                    "content_type": "text",
                    "content": (
                        "Python is a general-purpose programming language. "
                        "It is widely used for backend development, "
                        "automation, scripting, and data processing."
                    ),
                    "video_url": None,
                    "duration_minutes": 8,
                    "is_preview": True,
                },
                {
                    "title": "Python Beginner Video",
                    "description": "A public educational Python video.",
                    "content_type": "external",
                    "content": None,
                    "video_url": (
                        "https://www.youtube.com/watch?v=kqtD5dpn9C8"
                    ),
                    "duration_minutes": 60,
                    "is_preview": False,
                },
            ],
        },
        {
            "title": "Backend Development Basics",
            "description": "Core backend application concepts.",
            "lessons": [
                {
                    "title": "How Backend Applications Work",
                    "description": "Requests, responses, and application logic.",
                    "content_type": "text",
                    "content": (
                        "A backend application receives requests, "
                        "validates input, executes application logic, "
                        "communicates with data storage, and returns "
                        "structured responses."
                    ),
                    "video_url": None,
                    "duration_minutes": 12,
                    "is_preview": False,
                },
                {
                    "title": "Building APIs with Python",
                    "description": "A public educational API tutorial.",
                    "content_type": "external",
                    "content": None,
                    "video_url": (
                        "https://www.youtube.com/results?"
                        "search_query=Python+FastAPI+beginner+tutorial"
                    ),
                    "duration_minutes": 25,
                    "is_preview": False,
                },
            ],
        },
    ],

    "sql-database-fundamentals": [
        {
            "title": "Relational Database Basics",
            "description": "Tables, records, and relationships.",
            "lessons": [
                {
                    "title": "Introduction to Relational Databases",
                    "description": "Understanding relational data.",
                    "content_type": "text",
                    "content": (
                        "A relational database stores data in tables. "
                        "Tables contain rows and columns, and relationships "
                        "connect records through keys."
                    ),
                    "video_url": None,
                    "duration_minutes": 10,
                    "is_preview": True,
                },
                {
                    "title": "SQL Introduction Video",
                    "description": "A public educational SQL video.",
                    "content_type": "external",
                    "content": None,
                    "video_url": (
                        "https://www.youtube.com/results?"
                        "search_query=SQL+beginner+tutorial"
                    ),
                    "duration_minutes": 30,
                    "is_preview": False,
                },
            ],
        },
        {
            "title": "Writing SQL Queries",
            "description": "Basic SQL query operations.",
            "lessons": [
                {
                    "title": "SELECT and Filtering",
                    "description": "Retrieving and filtering records.",
                    "content_type": "text",
                    "content": (
                        "The SELECT statement retrieves data from tables. "
                        "The WHERE clause filters rows according to "
                        "specified conditions."
                    ),
                    "video_url": None,
                    "duration_minutes": 15,
                    "is_preview": False,
                },
                {
                    "title": "SQL Query Practice",
                    "description": "A public SQL query tutorial.",
                    "content_type": "external",
                    "content": None,
                    "video_url": (
                        "https://www.youtube.com/results?"
                        "search_query=SQL+SELECT+WHERE+JOIN+tutorial"
                    ),
                    "duration_minutes": 20,
                    "is_preview": False,
                },
            ],
        },
    ],

    "modern-frontend-development": [
        {
            "title": "Frontend Foundations",
            "description": "The browser and frontend application basics.",
            "lessons": [
                {
                    "title": "How the Web Frontend Works",
                    "description": "HTML, CSS, JavaScript, and browsers.",
                    "content_type": "text",
                    "content": (
                        "Frontend applications run in the browser. "
                        "HTML describes structure, CSS controls presentation, "
                        "and JavaScript provides application behavior."
                    ),
                    "video_url": None,
                    "duration_minutes": 10,
                    "is_preview": True,
                },
                {
                    "title": "Modern JavaScript Video",
                    "description": "A public educational JavaScript video.",
                    "content_type": "external",
                    "content": None,
                    "video_url": (
                        "https://www.youtube.com/results?"
                        "search_query=modern+JavaScript+beginner+tutorial"
                    ),
                    "duration_minutes": 30,
                    "is_preview": False,
                },
            ],
        },
        {
            "title": "TypeScript and Components",
            "description": "Typed frontend development concepts.",
            "lessons": [
                {
                    "title": "Introduction to TypeScript",
                    "description": "Types and safer JavaScript development.",
                    "content_type": "text",
                    "content": (
                        "TypeScript adds a static type system to JavaScript. "
                        "It helps identify many programming errors during "
                        "development and improves editor support."
                    ),
                    "video_url": None,
                    "duration_minutes": 12,
                    "is_preview": False,
                },
                {
                    "title": "React Components Video",
                    "description": "A public educational React video.",
                    "content_type": "external",
                    "content": None,
                    "video_url": (
                        "https://www.youtube.com/results?"
                        "search_query=React+components+TypeScript+tutorial"
                    ),
                    "duration_minutes": 25,
                    "is_preview": False,
                },
            ],
        },
    ],
}


def seed_course_contentMB(
    contextMB: SeedContextMB,
) -> None:

    dbMB = contextMB.dbMB

    for course_slugMB, sections_dataMB in COURSE_CONTENT_MB.items():

        courseMB = dbMB.scalar(
            select(CourseModelMB).where(
                CourseModelMB.slug == course_slugMB
            )
        )

        if courseMB is None:
            raise LookupError(
                f"Seed course not found: {course_slugMB}"
            )

        for section_positionMB, section_dataMB in enumerate(
            sections_dataMB,
            start=1,
        ):

            sectionMB, section_createdMB = get_or_createMB(
                dbMB=dbMB,
                modelMB=CourseSectionModelMB,
                lookupMB={
                    "course_id": courseMB.id,
                    "position": section_positionMB,
                },
                valuesMB={
                    "title": section_dataMB["title"],
                    "description": section_dataMB["description"],
                    "is_published": True,
                },
            )

            # Do not silently accept conflicting existing seed data.
            if sectionMB.title != section_dataMB["title"]:
                raise ValueError(
                    "Existing section does not match seed definition: "
                    f"{section_dataMB['title']}"
                )

            if section_createdMB:
                contextMB.record_createdMB("course_sections")
            else:
                contextMB.record_skippedMB("course_sections")

            for lesson_positionMB, lesson_dataMB in enumerate(
                section_dataMB["lessons"],
                start=1,
            ):

                lessonMB, lesson_createdMB = get_or_createMB(
                    dbMB=dbMB,
                    modelMB=LessonModelMB,
                    lookupMB={
                        "section_id": sectionMB.id,
                        "position": lesson_positionMB,
                    },
                    valuesMB={
                        "title": lesson_dataMB["title"],
                        "description": lesson_dataMB["description"],
                        "content": lesson_dataMB["content"],
                        "content_type": lesson_dataMB["content_type"],
                        "video_url": lesson_dataMB["video_url"],
                        "duration_minutes": (
                            lesson_dataMB["duration_minutes"]
                        ),
                        "is_preview": lesson_dataMB["is_preview"],
                        "is_published": True,
                    },
                )

                if lessonMB.title != lesson_dataMB["title"]:
                    raise ValueError(
                        "Existing lesson does not match seed definition: "
                        f"{lesson_dataMB['title']}"
                    )

                if lesson_createdMB:
                    contextMB.record_createdMB("lessons")
                else:
                    contextMB.record_skippedMB("lessons")
