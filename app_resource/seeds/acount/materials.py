from pathlib import Path
from app_resource.models.user import UserModelMB
from sqlalchemy import select

from app_resource.models.course import CourseModelMB
from app_resource.models.course_content import (
    CourseSectionModelMB,
    LessonMaterialModelMB,
    LessonModelMB,
)
from app_resource.models.stored_file import StoredFileModelMB

from app_resource.services.storage_service import StorageServiceMB

from app_resource.seeds.context import SeedContextMB
from app_resource.seeds.helpers import get_or_createMB


SEED_MATERIALS_MB = [
    {
        "course_slug": "python-backend-development",
        "material_title": "Python Backend Course Notes",
        "file_title": "Python Backend - Course Notes.pdf",
        "stored_name": "hii_seed_python_backend_notes.pdf",
        "pdf_lines": [
            "Python Backend Development",
            "Course Notes",
            "",
            "1. Python is a general-purpose programming language.",
            "2. Backend applications process requests and responses.",
            "3. APIs provide interfaces for application clients.",
            "4. Databases store and retrieve application data.",
            "",
            "Hii Learn - Development Seed Material",
        ],
    },
    {
        "course_slug": "sql-database-fundamentals",
        "material_title": "SQL Course Notes",
        "file_title": "SQL - Course Notes.pdf",
        "stored_name": "hii_seed_sql_notes.pdf",
        "pdf_lines": [
            "SQL and Database Fundamentals",
            "Course Notes",
            "",
            "1. Relational databases organize data into tables.",
            "2. Primary keys identify table records.",
            "3. Foreign keys represent relationships.",
            "4. SELECT retrieves records from a table.",
            "5. WHERE filters query results.",
            "",
            "Hii Learn - Development Seed Material",
        ],
    },
    {
        "course_slug": "modern-frontend-development",
        "material_title": "Frontend Course Notes",
        "file_title": "Frontend - Course Notes.pdf",
        "stored_name": "hii_seed_frontend_notes.pdf",
        "pdf_lines": [
            "Modern Frontend Development",
            "Course Notes",
            "",
            "1. HTML describes document structure.",
            "2. CSS controls visual presentation.",
            "3. JavaScript provides application behavior.",
            "4. TypeScript adds static typing to JavaScript.",
            "5. React builds interfaces using components.",
            "",
            "Hii Learn - Development Seed Material",
        ],
    },
]


def escape_pdf_textMB(
    valueMB: str,
) -> str:

    return (
        valueMB
        .replace("\\", "\\\\")
        .replace("(", "\\(")
        .replace(")", "\\)")
    )


def build_seed_pdfMB(
    linesMB: list[str],
) -> bytes:

    text_commandsMB = [
        "BT",
        "/F1 12 Tf",
        "50 760 Td",
    ]

    for indexMB, lineMB in enumerate(linesMB):

        if indexMB > 0:
            text_commandsMB.append("0 -24 Td")

        text_commandsMB.append(
            f"({escape_pdf_textMB(lineMB)}) Tj"
        )

    text_commandsMB.append("ET")

    contentMB = "\n".join(
        text_commandsMB
    )

    objectsMB = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (
            b"<< /Type /Page /Parent 2 0 R "
            b"/MediaBox [0 0 612 792] "
            b"/Resources << /Font << /F1 5 0 R >> >> "
            b"/Contents 4 0 R >>"
        ),
        (
            f"<< /Length {len(contentMB.encode('ascii'))} >>\n"
            f"stream\n{contentMB}\nendstream"
        ).encode("ascii"),
        (
            b"<< /Type /Font /Subtype /Type1 "
            b"/BaseFont /Helvetica >>"
        ),
    ]

    pdfMB = bytearray(
        b"%PDF-1.4\n"
    )

    offsetsMB = [0]

    for object_indexMB, object_dataMB in enumerate(
        objectsMB,
        start=1,
    ):

        offsetsMB.append(
            len(pdfMB)
        )

        pdfMB.extend(
            f"{object_indexMB} 0 obj\n".encode("ascii")
        )

        pdfMB.extend(object_dataMB)

        pdfMB.extend(
            b"\nendobj\n"
        )

    xref_offsetMB = len(pdfMB)

    pdfMB.extend(
        f"xref\n0 {len(objectsMB) + 1}\n".encode("ascii")
    )

    pdfMB.extend(
        b"0000000000 65535 f \n"
    )

    for offsetMB in offsetsMB[1:]:

        pdfMB.extend(
            f"{offsetMB:010d} 00000 n \n".encode("ascii")
        )

    pdfMB.extend(
        (
            f"trailer\n"
            f"<< /Size {len(objectsMB) + 1} /Root 1 0 R >>\n"
            f"startxref\n"
            f"{xref_offsetMB}\n"
            f"%%EOF\n"
        ).encode("ascii")
    )

    return bytes(pdfMB)


def get_course_first_lessonMB(
    contextMB: SeedContextMB,
    course_slugMB: str,
) -> LessonModelMB:

    dbMB = contextMB.dbMB

    courseMB = dbMB.scalar(
        select(CourseModelMB).where(
            CourseModelMB.slug == course_slugMB
        )
    )

    if courseMB is None:

        raise LookupError(
            f"Course not found: {course_slugMB}"
        )

    sectionMB = dbMB.scalar(
        select(CourseSectionModelMB)
        .where(
            CourseSectionModelMB.course_id == courseMB.id
        )
        .order_by(
            CourseSectionModelMB.position.asc()
        )
    )

    if sectionMB is None:

        raise LookupError(
            f"No section found for course: {course_slugMB}"
        )

    lessonMB = dbMB.scalar(
        select(LessonModelMB)
        .where(
            LessonModelMB.section_id == sectionMB.id
        )
        .order_by(
            LessonModelMB.position.asc()
        )
    )

    if lessonMB is None:

        raise LookupError(
            f"No lesson found for course: {course_slugMB}"
        )

    return lessonMB


def seed_lesson_materialsMB(
    contextMB: SeedContextMB,
) -> None:

    dbMB = contextMB.dbMB

    storage_serviceMB = StorageServiceMB()
 
    uploaderMB = dbMB.scalar(
       select(UserModelMB).where(
           UserModelMB.username == "hii.superadmin"
       )
   )

    if uploaderMB is None:

        raise LookupError(
            "Seed uploader account was not found."
        )

    for material_dataMB in SEED_MATERIALS_MB:

        lessonMB = get_course_first_lessonMB(
            contextMB,
            material_dataMB["course_slug"],
        )

        stored_nameMB = material_dataMB["stored_name"]

        stored_fileMB = dbMB.scalar(
            select(StoredFileModelMB).where(
                StoredFileModelMB.stored_name == stored_nameMB
            )
        )

        if stored_fileMB is None:

            pdf_contentMB = build_seed_pdfMB(
                material_dataMB["pdf_lines"]
            )

            file_informationMB = (
                storage_serviceMB.validate_uploaded_fileMB(
                    filename=material_dataMB["file_title"],
                    mime_type="application/pdf",
                    file_content=pdf_contentMB,
                )
            )

            expected_pathMB = (
                storage_serviceMB.storage_root
                / "learning"
                / stored_nameMB
            )

            if expected_pathMB.exists():

                raise FileExistsError(
                    "A seed file already exists on disk without "
                    "a matching database record: "
                    f"{expected_pathMB}. "
                    "It was not overwritten."
                )

            storage_pathMB = (
                storage_serviceMB.upload_fileMB(
                    file_content=pdf_contentMB,
                    stored_name=stored_nameMB,
                )
            )

            contextMB.register_created_fileMB(
                storage_serviceMB,
                storage_pathMB,
            )

            stored_fileMB, file_createdMB = get_or_createMB(
                dbMB=dbMB,
                modelMB=StoredFileModelMB,
                lookupMB={
                    "stored_name": stored_nameMB,
                },
                valuesMB={
                    "uploaded_by": uploaderMB.id,
                    "original_name": material_dataMB["file_title"],
                    "storage_path": storage_pathMB,
                    "mime_type": file_informationMB["mime_type"],
                    "file_extension": file_informationMB[
                        "file_extension"
                    ],
                    "file_size": file_informationMB["file_size"],
                    "storage_provider": "local",
                },
            )

            if file_createdMB:
                contextMB.record_createdMB("stored_files")
            else:
                contextMB.record_skippedMB("stored_files")

        else:

            contextMB.record_skippedMB("stored_files")

            storage_serviceMB.get_file_pathMB(
                stored_fileMB.storage_path
            )

        file_urlMB = storage_serviceMB.get_file_urlMB(
            stored_fileMB.id
        )

        materialMB, material_createdMB = get_or_createMB(
            dbMB=dbMB,
            modelMB=LessonMaterialModelMB,
            lookupMB={
                "lesson_id": lessonMB.id,
                "title": material_dataMB["material_title"],
            },
            valuesMB={
                "file_url": file_urlMB,
                "file_type": "pdf",
                "file_size": stored_fileMB.file_size,
            },
        )

        if material_createdMB:
            contextMB.record_createdMB("lesson_materials")
        else:
            contextMB.record_skippedMB("lesson_materials")