
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app_resource.models.stored_file import StoredFileModelMB
from app_resource.models.course_content import LessonMaterialModelMB


class StoredFileRepositoryMB:

    def __init__(self, db: Session):
        self.db = db

    def create_file_recordMB(self, file_data: dict):

        stored_file = StoredFileModelMB(**file_data)

        self.db.add(stored_file)
        self.db.flush()
        self.db.refresh(stored_file)

        return stored_file

    def get_file_by_idMB(self, file_id: int):

        statement = select(
            StoredFileModelMB
        ).where(
            StoredFileModelMB.id == file_id
        )

        return self.db.scalar(statement)

    def get_files_by_userMB(
        self,
        user_id: int,
        page: int = 1,
        page_size: int = 20,
    ):

        statement = select(
            StoredFileModelMB
        ).where(
            StoredFileModelMB.uploaded_by == user_id
        )

        count_statement = select(
            func.count(StoredFileModelMB.id)
        ).where(
            StoredFileModelMB.uploaded_by == user_id
        )

        total = self.db.scalar(count_statement) or 0

        statement = statement.order_by(
            StoredFileModelMB.created_at.desc(),
            StoredFileModelMB.id.desc(),
        ).offset(
            (page - 1) * page_size
        ).limit(page_size)

        items = list(self.db.scalars(statement).all())

        return items, total

    def delete_file_recordMB(
        self,
        stored_file: StoredFileModelMB,
    ):

        self.db.delete(stored_file)
        self.db.flush()

    def get_lesson_material_referencesMB(
        self,
        file_id: int,
    ):

        expected_url = f"/api/v1/files/{file_id}/download"

        statement = select(
            LessonMaterialModelMB
        ).where(
            LessonMaterialModelMB.file_url == expected_url
        )

        return list(self.db.scalars(statement).all())

    def get_file_by_storage_pathMB(
        self,
        storage_path: str,
    ):

        statement = select(
            StoredFileModelMB
        ).where(
            StoredFileModelMB.storage_path == storage_path
        )

        return self.db.scalar(statement)
