from typing import Any

from sqlalchemy.orm import Session


class SeedContextMB:

    def __init__(self, dbMB: Session):

        self.dbMB = dbMB

        self.createdMB: dict[str, int] = {}

        self.skippedMB: dict[str, int] = {}

        self.created_filesMB: list[tuple[Any, str]] = []

    def record_createdMB(
        self,
        entity_nameMB: str,
    ) -> None:

        self.createdMB[entity_nameMB] = (
            self.createdMB.get(entity_nameMB, 0) + 1
        )

    def record_skippedMB(
        self,
        entity_nameMB: str,
    ) -> None:

        self.skippedMB[entity_nameMB] = (
            self.skippedMB.get(entity_nameMB, 0) + 1
        )

    def register_created_fileMB(
        self,
        storage_serviceMB: Any,
        storage_pathMB: str,
    ) -> None:

        self.created_filesMB.append(
            (
                storage_serviceMB,
                storage_pathMB,
            )
        )

    def cleanup_created_filesMB(self) -> None:

        for storage_serviceMB, storage_pathMB in reversed(
            self.created_filesMB
        ):

            try:

                storage_serviceMB.delete_fileMB(
                    storage_pathMB
                )

            except Exception as errorMB:

                print(
                    "Seed file cleanup failed:",
                    storage_pathMB,
                    str(errorMB),
                )

        self.created_filesMB.clear()

    def get_reportMB(self) -> dict:

        return {
            "created": self.createdMB,
            "skipped": self.skippedMB,
            "total_created": sum(
                self.createdMB.values()
            ),
            "total_skipped": sum(
                self.skippedMB.values()
            ),
        }