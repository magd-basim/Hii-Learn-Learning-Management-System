
import io
import os
import uuid
import zipfile

from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


class StorageServiceMB:

    ALLOWED_FILE_TYPES = {
        ".pdf": {
            "application/pdf",
        },
        ".docx": {
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        },
        ".pptx": {
            "application/vnd.openxmlformats-officedocument.presentationml.presentation",
        },
        ".xlsx": {
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        },
        ".png": {
            "image/png",
        },
        ".jpg": {
            "image/jpeg",
        },
        ".jpeg": {
            "image/jpeg",
        },
        ".mp4": {
            "video/mp4",
        },
    }

    def __init__(self):

        configured_storage_path = os.getenv(
            "HII_LEARN_STORAGE_PATH",
            "var/uploads",
        )

        self.storage_root = Path(
            configured_storage_path
        ).resolve()

        self.storage_root.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.max_file_size = int(
            os.getenv(
                "HII_LEARN_MAX_FILE_SIZE",
                str(20 * 1024 * 1024),
            )
        )

    def validate_uploaded_fileMB(
        self,
        filename: str,
        mime_type: str,
        file_content: bytes,
    ):

        if not filename or not filename.strip():
            raise ValueError("File name is required")

        if (
            Path(filename).name != filename
            or "/" in filename
            or "\\" in filename
        ):
            raise ValueError("Invalid file name")

        if not file_content:
            raise ValueError("Uploaded file is empty")

        if len(file_content) > self.max_file_size:
            raise ValueError(
                f"File size exceeds the maximum allowed size "
                f"of {self.max_file_size} bytes"
            )

        extension = Path(filename).suffix.lower()

        allowed_mime_types = self.ALLOWED_FILE_TYPES.get(
            extension
        )

        if not allowed_mime_types:
            raise ValueError("Unsupported file extension")

        if mime_type not in allowed_mime_types:
            raise ValueError(
                "File MIME type does not match its extension"
            )

        self.validate_file_signatureMB(
            extension,
            file_content,
        )

        return {
            "file_extension": extension,
            "mime_type": mime_type,
            "file_size": len(file_content),
        }

    def validate_file_signatureMB(
        self,
        extension: str,
        file_content: bytes,
    ):

        if extension == ".pdf":

            if not file_content.startswith(b"%PDF-"):
                raise ValueError("Invalid PDF file signature")

        elif extension == ".png":

            if not file_content.startswith(
                b"\x89PNG\r\n\x1a\n"
            ):
                raise ValueError("Invalid PNG file signature")

        elif extension in (".jpg", ".jpeg"):

            if not file_content.startswith(b"\xff\xd8\xff"):
                raise ValueError("Invalid JPEG file signature")

        elif extension == ".mp4":

            if (
                len(file_content) < 12
                or file_content[4:8] != b"ftyp"
            ):
                raise ValueError("Invalid MP4 file signature")

        elif extension in (".docx", ".pptx", ".xlsx"):

            if not file_content.startswith(b"PK\x03\x04"):
                raise ValueError(
                    "Invalid Office document signature"
                )

            self.validate_office_archiveMB(
                extension,
                file_content,
            )

    def validate_office_archiveMB(
        self,
        extension: str,
        file_content: bytes,
    ):

        try:

            with zipfile.ZipFile(
                io.BytesIO(file_content)
            ) as archive:

                file_names = set(archive.namelist())

        except zipfile.BadZipFile:
            raise ValueError(
                "Invalid Office document archive"
            )

        if "[Content_Types].xml" not in file_names:
            raise ValueError(
                "Invalid Office document structure"
            )

        required_entries = {
            ".docx": "word/document.xml",
            ".pptx": "ppt/presentation.xml",
            ".xlsx": "xl/workbook.xml",
        }

        if required_entries[extension] not in file_names:
            raise ValueError(
                "Office document content does not match its extension"
            )

    def generate_unique_file_nameMB(
        self,
        original_filename: str,
    ) -> str:

        extension = Path(original_filename).suffix.lower()

        return f"{uuid.uuid4().hex}{extension}"

    def upload_fileMB(
        self,
        file_content: bytes,
        stored_name: str,
    ) -> str:

        if (
            not stored_name
            or Path(stored_name).name != stored_name
            or "/" in stored_name
            or "\\" in stored_name
        ):
            raise ValueError("Invalid stored file name")

        relative_path = Path("learning") / stored_name

        absolute_path = (
            self.storage_root / relative_path
        ).resolve()

        if not absolute_path.is_relative_to(
            self.storage_root
        ):
            raise ValueError("Invalid storage destination")

        absolute_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        with absolute_path.open("xb") as file:
            file.write(file_content)

        return relative_path.as_posix()

    def get_file_pathMB(
        self,
        storage_path: str,
    ) -> Path:

        relative_path = Path(storage_path)

        if relative_path.is_absolute():
            raise ValueError("Invalid storage path")

        absolute_path = (
            self.storage_root / relative_path
        ).resolve()

        if not absolute_path.is_relative_to(
            self.storage_root
        ):
            raise ValueError("Invalid storage path")

        if not absolute_path.is_file():
            raise FileNotFoundError(
                "Stored file does not exist"
            )

        return absolute_path

    def delete_fileMB(
        self,
        storage_path: str,
    ):

        relative_path = Path(storage_path)

        if relative_path.is_absolute():
            raise ValueError("Invalid storage path")

        absolute_path = (
            self.storage_root / relative_path
        ).resolve()

        if not absolute_path.is_relative_to(
            self.storage_root
        ):
            raise ValueError("Invalid storage path")

        if absolute_path.exists() and absolute_path.is_file():
            absolute_path.unlink()

        return True

    def get_file_urlMB(self, file_id: int) -> str:

        return f"/api/v1/files/{file_id}/download"
